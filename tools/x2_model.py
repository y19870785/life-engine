"""X2-B 真实模型出口：单端点、无重试、无重定向、硬预算、账本在 fixture 之外。

设计边界（与 docs/planning/LE-RESET-01-X2-A-MODEL-TRIAL-CONTRACT.md 对齐）：

- 端点、模型、凭据引用全部来自固定配置文件，**调用者不能传 URL / header / key**。
- 仅 HTTPS；拒绝 userinfo、query、fragment；关闭继承的代理环境与重定向。
- 不流式、不工具调用、不自动重试；每次请求有 max_tokens 与 body 字节上限。
- 账本按 authorization id 持久化，置于 fixture 之外：新会话、新 fixture、重开进程
  都不归零；账本丢失或与配置摘要不符时停止，不新建零预算账本继续。
- 无法确定用量时按最坏情况记账（输入按字节下界折算、输出按 max_tokens），
  宁可少发一次，不虚报便宜。
"""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import ssl
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = 'X2-B-L1.0'
LEDGER_LOCK_SECONDS = 5

# 只有在这个窗口内允许出网；由审计钩子检查，避免任何旁路连接。
_ALLOWED = False


def network_allowed():
    return _ALLOWED


@contextlib.contextmanager
def network_window():
    global _ALLOWED
    _ALLOWED = True
    try:
        yield
    finally:
        _ALLOWED = False

# 硬上限：配置只能更小，不能更大。防止一次配置失误烧掉远超预期的额度。
HARD_REQUESTS_TOTAL = 240
HARD_INPUT_TOKENS_TOTAL = 800000
HARD_OUTPUT_TOKENS_TOTAL = 120000
HARD_BODY_BYTES = 16384
HARD_OUTPUT_TOKENS_PER_REQUEST = 512
HARD_TIMEOUT_SECONDS = 120


class ModelError(Exception):
    def __init__(self, code, detail=''):
        self.code, self.detail = code, detail
        super().__init__(code)


def _text(value, maximum, empty=False):
    if type(value) is not str:
        raise ModelError('MODEL_CONFIG_INVALID', 'type')
    value = value.strip()
    if (not value and not empty) or len(value) > maximum:
        raise ModelError('MODEL_CONFIG_INVALID', 'length')
    return value


def _positive_int(value, maximum, name):
    if type(value) is not int or value < 1 or value > maximum:
        raise ModelError('MODEL_CONFIG_INVALID', name)
    return value


def _endpoint(value):
    value = _text(value, 512)
    if not value.startswith('https://'):
        raise ModelError('MODEL_CONFIG_INVALID', 'endpoint_scheme')
    parsed = urllib.parse.urlsplit(value)
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ModelError('MODEL_CONFIG_INVALID', 'endpoint_parts')
    if not parsed.hostname or parsed.scheme != 'https':
        raise ModelError('MODEL_CONFIG_INVALID', 'endpoint_host')
    return value


class ModelConfig:
    """固定配置；加载后不可被调用方改写。"""

    FIELDS = {'authorization_id', 'endpoint', 'model', 'credential_ref', 'max_requests_total',
              'max_input_tokens_total', 'max_output_tokens_total', 'max_output_tokens_per_request',
              'max_body_bytes', 'timeout_seconds', 'temperature'}

    def __init__(self, values):
        missing = self.FIELDS - set(values)
        if missing:
            raise ModelError('MODEL_CONFIG_INVALID', 'missing:' + ','.join(sorted(missing)))
        if set(values) - self.FIELDS:
            raise ModelError('MODEL_CONFIG_INVALID', 'unknown:' + ','.join(sorted(set(values) - self.FIELDS)))
        self.authorization_id = _text(values['authorization_id'], 64)
        self.endpoint = _endpoint(values['endpoint'])
        self.model = _text(values['model'], 128)
        self.credential_ref = _text(values['credential_ref'], 128)
        if not self.credential_ref.startswith('env:') or len(self.credential_ref) <= 4:
            raise ModelError('MODEL_CONFIG_INVALID', 'credential_ref')
        self.max_requests_total = _positive_int(values['max_requests_total'], HARD_REQUESTS_TOTAL, 'max_requests_total')
        self.max_input_tokens_total = _positive_int(values['max_input_tokens_total'], HARD_INPUT_TOKENS_TOTAL, 'max_input_tokens_total')
        self.max_output_tokens_total = _positive_int(values['max_output_tokens_total'], HARD_OUTPUT_TOKENS_TOTAL, 'max_output_tokens_total')
        self.max_output_tokens_per_request = _positive_int(values['max_output_tokens_per_request'], HARD_OUTPUT_TOKENS_PER_REQUEST, 'max_output_tokens_per_request')
        self.max_body_bytes = _positive_int(values['max_body_bytes'], HARD_BODY_BYTES, 'max_body_bytes')
        self.timeout_seconds = _positive_int(values['timeout_seconds'], HARD_TIMEOUT_SECONDS, 'timeout_seconds')
        temperature = values['temperature']
        if type(temperature) not in (int, float) or not 0 <= temperature <= 2:
            raise ModelError('MODEL_CONFIG_INVALID', 'temperature')
        self.temperature = float(temperature)
        self.digest = hashlib.sha256(json.dumps(
            {k: getattr(self, k) for k in sorted(self.FIELDS)},
            sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()

    @classmethod
    def load(cls, path):
        path = Path(path)
        if not path.is_file() or path.stat().st_size > HARD_BODY_BYTES:
            raise ModelError('MODEL_CONFIG_MISSING', str(path))
        try:
            values = json.loads(path.read_text(encoding='utf-8'))
        except ValueError:
            raise ModelError('MODEL_CONFIG_INVALID', 'json') from None
        if not isinstance(values, dict):
            raise ModelError('MODEL_CONFIG_INVALID', 'object')
        return cls(values)

    def credential(self, environ=None):
        environ = os.environ if environ is None else environ
        value = environ.get(self.credential_ref[4:])
        if not value:
            raise ModelError('MODEL_CREDENTIAL_MISSING', self.credential_ref)
        return value


class Ledger:
    """按 authorization 持有的预算账本：跨进程互斥、原子写、与配置摘要绑定。

    每个进程都会在锁内重新读取文件再计算，避免两个进程各自用内存计数覆盖对方；
    已存在过的账本若在运行中消失，拒绝按零重新开始。
    """

    def __init__(self, path, config):
        self.path, self.config = Path(path), config
        self.requests = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self._worst_input = 0
        self._existed = self.path.exists()
        self._load()

    def _locked(self):
        from life_engine import durable
        return durable.locked(self.path.parent, 'model-ledger', timeout=LEDGER_LOCK_SECONDS)

    def _load(self, *, required=False):
        if not self.path.exists():
            if required and self._existed:
                raise ModelError('MODEL_LEDGER_MISSING', 'field')
            return
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
        except ValueError:
            raise ModelError('MODEL_LEDGER_CORRUPT', 'json') from None
        if data.get('config_digest') != self.config.digest:
            raise ModelError('MODEL_LEDGER_MISMATCH', 'digest')
        try:
            self.requests = int(data['requests'])
            self.input_tokens = int(data['input_tokens'])
            self.output_tokens = int(data['output_tokens'])
        except (KeyError, TypeError, ValueError):
            raise ModelError('MODEL_LEDGER_CORRUPT', 'fields') from None
        self._existed = True

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=str(self.path.parent), prefix='.ledger-')
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump({'authorization_id': self.config.authorization_id,
                           'config_digest': self.config.digest,
                           'requests': self.requests,
                           'input_tokens': self.input_tokens,
                           'output_tokens': self.output_tokens,
                           'updated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())},
                          stream, ensure_ascii=False)
            os.replace(temporary, str(self.path))
            self._existed = True
        except Exception:
            if os.path.exists(temporary):
                os.unlink(temporary)
            raise

    def reserve(self, worst_input_tokens):
        """发请求前先记账：锁内重读、宁可多算，不能少算。"""
        worst_output = self.config.max_output_tokens_per_request
        with self._locked():
            self._load(required=True)
            if self.requests + 1 > self.config.max_requests_total:
                raise ModelError('MODEL_BUDGET_EXHAUSTED', 'requests')
            if self.input_tokens + worst_input_tokens > self.config.max_input_tokens_total:
                raise ModelError('MODEL_BUDGET_EXHAUSTED', 'input_tokens')
            if self.output_tokens + worst_output > self.config.max_output_tokens_total:
                raise ModelError('MODEL_BUDGET_EXHAUSTED', 'output_tokens')
            self.requests += 1
            self.input_tokens += worst_input_tokens
            self.output_tokens += worst_output
            self.save()

    def settle(self, actual_input, actual_output):
        """按真实用量回补差额；actual 为 None 时保留最坏记账。"""
        with self._locked():
            self._load(required=True)
            if actual_input is None or actual_output is None:
                self.save()
                return
            self.input_tokens += int(actual_input) - self._worst_input
            self.output_tokens += int(actual_output) - self.config.max_output_tokens_per_request
            self.save()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ModelError('MODEL_REDIRECT_DENIED', 'redirect')


def build_messages(character, boundary, recall_block, turns, user_text, meta_rules=''):
    """固定形状的消息：角色 + 扮演边界 + 回忆包 + 元规则（最后）+ 近几轮 + 本轮输入。

    元规则放在系统提示末尾：它约束的是"被直接追问时怎么答"，必须比角色卡更靠后，
    否则会被角色设定压过去。
    """
    system = [character.strip(), '', boundary.strip()]
    if recall_block.strip():
        system += ['', '可用回忆（来自过去的扮演，不是现实经历）：', recall_block.strip()]
    if meta_rules.strip():
        system += ['', meta_rules.strip()]
    messages = [{'role': 'system', 'content': '\n'.join(system).strip()}]
    for turn in turns:
        messages.append({'role': 'user', 'content': turn['user']})
        messages.append({'role': 'assistant', 'content': turn['model']})
    messages.append({'role': 'user', 'content': user_text})
    return messages


class ModelClient:
    """唯一的模型网络出口。调用方只能决定消息与是否发送，不能改端点或凭据。"""

    def __init__(self, config, ledger, environ=None, opener=None):
        self.config, self.ledger = config, ledger
        self._credential = config.credential(environ)
        context = ssl.create_default_context()
        self._opener = opener or urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            urllib.request.HTTPSHandler(context=context),
            _NoRedirect())

    def payload(self, messages):
        body = json.dumps({'model': self.config.model, 'messages': messages,
                           'max_tokens': self.config.max_output_tokens_per_request,
                           'temperature': self.config.temperature, 'stream': False},
                          ensure_ascii=False).encode('utf-8')
        if len(body) > self.config.max_body_bytes:
            raise ModelError('MODEL_BODY_TOO_LARGE', str(len(body)))
        return body

    def reply(self, messages):
        body = self.payload(messages)
        # 输入 token 无法离线精确计数时，用 UTF-8 字节数作下界并明确标注。
        worst_input = len(body)
        self.ledger._worst_input = worst_input
        self.ledger.reserve(worst_input)
        request = urllib.request.Request(self.config.endpoint, data=body, method='POST', headers={
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + self._credential,
            'Accept': 'application/json',
            'User-Agent': 'life-engine-x2/' + VERSION,
        })
        try:
            with network_window():
                with self._opener.open(request, timeout=self.config.timeout_seconds) as response:
                    if response.status != 200:
                        raise ModelError('MODEL_HTTP_ERROR', str(response.status))
                    raw = response.read(self.config.max_body_bytes + 1)
        except urllib.error.HTTPError as exc:
            raise ModelError('MODEL_HTTP_ERROR', str(exc.code)) from None
        except ModelError:
            raise
        except (urllib.error.URLError, TimeoutError, OSError):
            raise ModelError('MODEL_TRANSPORT_ERROR', 'unknown_outcome') from None
        except Exception as exc:  # 任何未预期失败都必须变成可读错误，不能逃出成 RECOVERY_REQUIRED
            raise ModelError('MODEL_CLIENT_ERROR', type(exc).__name__) from None
        if len(raw) > self.config.max_body_bytes:
            raise ModelError('MODEL_RESPONSE_TOO_LARGE', str(len(raw)))
        try:
            data = json.loads(raw.decode('utf-8'))
            text = data['choices'][0]['message']['content']
            usage = data.get('usage') or {}
        except (ValueError, KeyError, IndexError, TypeError):
            raise ModelError('MODEL_RESPONSE_INVALID', 'json') from None
        if type(text) is not str or not text.strip():
            raise ModelError('MODEL_CONTENT_EMPTY', 'empty')
        if len(text.encode('utf-8')) > 8192:
            raise ModelError('MODEL_CONTENT_TOO_LARGE', 'length')
        prompt_tokens = usage.get('prompt_tokens')
        completion_tokens = usage.get('completion_tokens')
        self.ledger.settle(prompt_tokens if type(prompt_tokens) is int else None,
                           completion_tokens if type(completion_tokens) is int else None)
        return text.strip()

    @classmethod
    def from_path(cls, config_path, ledger_path, environ=None):
        config = ModelConfig.load(config_path)
        return cls(config, Ledger(ledger_path, config), environ=environ)
