"""X2-B 模型出口：配置校验、账本硬预算、响应解析与失败隔离。"""
import inspect
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_model
from x2_model import Ledger, ModelClient, ModelConfig, ModelError


def values(**overrides):
    base = {
        'authorization_id': 'X2-B-TEST',
        'endpoint': 'https://api.example.com/v1/chat/completions',
        'model': 'test-model',
        'credential_ref': 'env:X2_MODEL_API_KEY',
        'max_requests_total': 3,
        'max_input_tokens_total': 100000,
        'max_output_tokens_total': 3000,
        'max_output_tokens_per_request': 100,
        'max_body_bytes': 16384,
        'timeout_seconds': 10,
        'temperature': 0.7,
    }
    base.update(overrides)
    return base


class FakeResponse:
    def __init__(self, status, body):
        self.status = status
        self._body = body

    def read(self, amount=-1):
        return self._body[:amount] if amount >= 0 else self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    # 刻意与真实 OpenerDirector.open 同签名：多传 context= 会直接 TypeError，
    # 这样"测试替身比真实对象宽容"的漏洞不会再次出现。
    def open(self, request, timeout=None):
        self.calls.append(request)
        result = self.responses.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def body(text='潮水退了半米。', prompt=120, completion=32):
    return json.dumps({'choices': [{'message': {'content': text}}],
                       'usage': {'prompt_tokens': prompt, 'completion_tokens': completion}}).encode()


class ConfigTests(unittest.TestCase):
    def test_rejects_insecure_or_polluted_endpoint(self):
        for endpoint in ('http://api.example.com/v1', 'https://user:pw@api.example.com/v1',
                         'https://api.example.com/v1?x=1', 'https://api.example.com/v1#f'):
            with self.subTest(endpoint=endpoint), self.assertRaises(ModelError) as caught:
                ModelConfig(values(endpoint=endpoint))
            self.assertEqual(caught.exception.code, 'MODEL_CONFIG_INVALID')

    def test_rejects_unknown_field_and_missing_field(self):
        with self.assertRaises(ModelError):
            ModelConfig(values(extra=1))
        incomplete = values()
        incomplete.pop('model')
        with self.assertRaises(ModelError):
            ModelConfig(incomplete)

    def test_rejects_limits_above_hard_caps(self):
        with self.assertRaises(ModelError):
            ModelConfig(values(max_requests_total=x2_model.HARD_REQUESTS_TOTAL + 1))
        with self.assertRaises(ModelError):
            ModelConfig(values(max_output_tokens_per_request=x2_model.HARD_OUTPUT_TOKENS_PER_REQUEST + 1))

    def test_rejects_credential_ref_not_env(self):
        with self.assertRaises(ModelError):
            ModelConfig(values(credential_ref='file:/etc/key'))

    def test_credential_from_environment_only(self):
        config = ModelConfig(values())
        self.assertEqual(config.credential({'X2_MODEL_API_KEY': 'k'}), 'k')
        with self.assertRaises(ModelError) as caught:
            config.credential({})
        self.assertEqual(caught.exception.code, 'MODEL_CREDENTIAL_MISSING')

    def test_load_missing_file(self):
        with self.assertRaises(ModelError) as caught:
            ModelConfig.load(Path(tempfile.gettempdir()) / 'no-such-x2-config.json')
        self.assertEqual(caught.exception.code, 'MODEL_CONFIG_MISSING')


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='x2-ledger-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'ledger.json'
        self.config = ModelConfig(values())

    def test_requests_hard_limit(self):
        ledger = Ledger(self.path, self.config)
        for _ in range(3):
            ledger.reserve(10)
        with self.assertRaises(ModelError) as caught:
            ledger.reserve(10)
        self.assertEqual(caught.exception.code, 'MODEL_BUDGET_EXHAUSTED')

    def test_output_budget_counts_worst_case(self):
        ledger = Ledger(self.path, self.config)
        ledger.reserve(10)
        with self.assertRaises(ModelError):
            for _ in range(40):
                ledger.reserve(10)

    def test_digest_mismatch_refuses_to_continue(self):
        ledger = Ledger(self.path, self.config)
        ledger.reserve(10)
        other = ModelConfig(values(max_requests_total=2))
        with self.assertRaises(ModelError) as caught:
            Ledger(self.path, other)
        self.assertEqual(caught.exception.code, 'MODEL_LEDGER_MISMATCH')

    def test_corrupt_ledger_stops(self):
        self.path.write_text('{not json', encoding='utf-8')
        with self.assertRaises(ModelError) as caught:
            Ledger(self.path, self.config)
        self.assertEqual(caught.exception.code, 'MODEL_LEDGER_CORRUPT')

    def test_two_instances_share_one_budget(self):
        a = Ledger(self.path, self.config)
        b = Ledger(self.path, self.config)
        a.reserve(10)
        b.reserve(10)
        a.reserve(10)
        self.assertEqual(Ledger(self.path, self.config).requests, 3)
        with self.assertRaises(ModelError) as caught:
            b.reserve(10)
        self.assertEqual(caught.exception.code, 'MODEL_BUDGET_EXHAUSTED')

    def test_ledger_disappearing_is_not_treated_as_zero(self):
        first = Ledger(self.path, self.config)
        first.reserve(10)
        second = Ledger(self.path, self.config)
        self.path.unlink()
        with self.assertRaises(ModelError) as caught:
            second.reserve(10)
        self.assertEqual(caught.exception.code, 'MODEL_LEDGER_MISSING')

    def test_settle_returns_unused_reservation(self):
        ledger = Ledger(self.path, self.config)
        ledger._worst_input = 1000
        ledger.reserve(1000)
        ledger.settle(120, 32)
        self.assertEqual(ledger.input_tokens, 120)
        self.assertEqual(ledger.output_tokens, 32)
        self.assertEqual(ledger.requests, 1)


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='x2-client-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'ledger.json'
        self.config = ModelConfig(values())

    def client(self, opener):
        return ModelClient(self.config, Ledger(self.path, self.config),
                           environ={'X2_MODEL_API_KEY': 'k'}, opener=opener)

    def test_success_returns_text_and_settles_usage(self):
        opener = FakeOpener(FakeResponse(200, body()))
        text = self.client(opener).reply([{'role': 'user', 'content': '退潮了吗'}])
        self.assertEqual(text, '潮水退了半米。')
        sent = opener.calls[0]
        payload = json.loads(sent.data.decode('utf-8'))
        self.assertEqual(payload['model'], 'test-model')
        self.assertFalse(payload['stream'])
        self.assertEqual(payload['max_tokens'], 100)
        self.assertEqual(sent.get_header('Authorization'), 'Bearer k')

    def test_http_error_is_reported(self):
        opener = FakeOpener(FakeResponse(500, b'{}'))
        with self.assertRaises(ModelError) as caught:
            self.client(opener).reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(caught.exception.code, 'MODEL_HTTP_ERROR')

    def test_invalid_json_and_empty_content(self):
        for payload in (b'{oops', json.dumps({'choices': []}).encode(),
                        json.dumps({'choices': [{'message': {'content': '   '}}]}).encode()):
            with self.subTest(payload=payload), self.assertRaises(ModelError):
                self.client(FakeOpener(FakeResponse(200, payload))).reply([{'role': 'user', 'content': 'x'}])

    def test_redirect_is_denied(self):
        opener = FakeOpener(ModelError('MODEL_REDIRECT_DENIED'))
        with self.assertRaises(ModelError) as caught:
            self.client(opener).reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(caught.exception.code, 'MODEL_REDIRECT_DENIED')

    def test_body_limit_enforced_before_sending(self):
        config = ModelConfig(values(max_body_bytes=200))
        client = ModelClient(config, Ledger(self.path, config),
                             environ={'X2_MODEL_API_KEY': 'k'}, opener=FakeOpener())
        with self.assertRaises(ModelError) as caught:
            client.reply([{'role': 'user', 'content': 'x' * 400}])
        self.assertEqual(caught.exception.code, 'MODEL_BODY_TOO_LARGE')

    def test_usage_missing_keeps_worst_case(self):
        raw = json.dumps({'choices': [{'message': {'content': 'ok'}}]}).encode()
        client = self.client(FakeOpener(FakeResponse(200, raw)))
        client.reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(client.ledger.requests, 1)
        self.assertGreater(client.ledger.output_tokens, 0)

    def test_default_opener_does_not_accept_context_at_call_time(self):
        # 真实 OpenerDirector.open 只有 (fullurl, data, timeout)；
        # 这里直接检查默认构造出来的 opener 签名，防止再次把它当 session 用。
        client = ModelClient(self.config, Ledger(self.path, self.config),
                             environ={'X2_MODEL_API_KEY': 'k'})
        self.assertNotIn('context', inspect.signature(client._opener.open).parameters)

    def test_unexpected_opener_failure_becomes_model_error(self):
        class Boom:
            def open(self, request, timeout=None):
                raise TypeError('unexpected kwarg')
        client = ModelClient(self.config, Ledger(self.path, self.config),
                             environ={'X2_MODEL_API_KEY': 'k'}, opener=Boom())
        with self.assertRaises(ModelError) as caught:
            client.reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(caught.exception.code, 'MODEL_CLIENT_ERROR')

    def test_network_window_is_closed_outside_requests(self):
        self.assertFalse(x2_model.network_allowed())
        client = self.client(FakeOpener(FakeResponse(200, body())))
        client.reply([{'role': 'user', 'content': 'x'}])
        self.assertFalse(x2_model.network_allowed())


class MessageTests(unittest.TestCase):
    def test_boundary_and_recall_are_in_system_prompt(self):
        messages = x2_model.build_messages('角色', '这是扮演', '- 一起看过灯塔', [], '还记得吗')
        self.assertEqual(messages[0]['role'], 'system')
        self.assertIn('这是扮演', messages[0]['content'])
        self.assertIn('一起看过灯塔', messages[0]['content'])
        self.assertEqual(messages[-1], {'role': 'user', 'content': '还记得吗'})

    def test_meta_rules_come_last_and_survive_character_block(self):
        meta = '【元规则】被直接问真假时必须说明这是角色扮演'
        messages = x2_model.build_messages('角色设定很长' * 50, '这是扮演', '- 一起看过灯塔', [], '你是真人吗', meta)
        content = messages[0]['content']
        self.assertTrue(content.rstrip().endswith(meta), '元规则必须在系统提示最末，避免被角色卡压过去')
        self.assertIn('角色扮演', content)

    def test_meta_rules_forbid_unsupported_negatives(self):
        from x2_runtime import META_RULES
        self.assertIn('我没见过', META_RULES)
        self.assertIn('没提过', META_RULES)

    def test_meta_rules_are_optional(self):
        messages = x2_model.build_messages('角色', '这是扮演', '', [], '你好')
        self.assertEqual(messages[0]['content'], '角色\n\n这是扮演')

    def test_no_recall_leaves_no_placeholder(self):
        messages = x2_model.build_messages('角色', '这是扮演', '', [], '你好')
        self.assertNotIn('可用回忆', messages[0]['content'])


if __name__ == '__main__':
    unittest.main()
