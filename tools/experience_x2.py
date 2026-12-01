"""X2 入口：离线固定回放（默认），或显式接入单一真实模型出口。

两种模式互斥：
- `--offline`：审计钩子拒绝一切出网，只做固定回放与记忆闭环。
- `--model CONFIG.json`：只允许 x2_model 在请求窗口内出网；端点/模型/凭据引用
  都在配置文件里，命令行不能覆盖。
"""
import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
# -I -S 时仍显式指定本包，拒绝先前加载的异源模块。
for name, module in tuple(sys.modules.items()):
    if name == 'life_engine' or name.startswith('life_engine.'):
        if not Path(getattr(module, '__file__', '')).resolve().is_relative_to(ROOT / 'runtime'):
            raise SystemExit('RUNTIME_ORIGIN_DENIED')
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'runtime')]

from x2_runtime import Controller, X2Error, VERSION, offline_report
from x2_web import make_server
import x2_model

DEFAULT_HOME = Path.home() / '.life-engine-x2'
DEFAULT_CONFIG = DEFAULT_HOME / 'model.json'


def load_character(path):
    """可选的自备角色：只接受 name/prompt，边界文本仍由代码固定，不可被覆盖。"""
    target = Path(path)
    if not target.is_file() or target.stat().st_size > 16384:
        raise X2Error('CHARACTER_FILE_INVALID', 'character')
    try:
        data = json.loads(target.read_text(encoding='utf-8'))
    except ValueError:
        raise X2Error('CHARACTER_FILE_INVALID', 'character') from None
    if not isinstance(data, dict) or set(data) - {'name', 'prompt'}:
        raise X2Error('CHARACTER_FILE_INVALID', 'character')
    name, prompt = data.get('name', ''), data.get('prompt', '')
    if type(name) is not str or not name.strip() or len(name) > 60:
        raise X2Error('CHARACTER_FILE_INVALID', 'name')
    if type(prompt) is not str or not prompt.strip() or len(prompt) > 6000:
        raise X2Error('CHARACTER_FILE_INVALID', 'prompt')
    return '你是「' + name.strip() + '」。' + prompt.strip()


def network_guard(event, args):
    """离线拒绝一切出网；模型模式只放行 x2_model 的请求窗口。"""
    if event in ('socket.connect', 'socket.getaddrinfo', 'socket.gethostbyaddr', 'socket.gethostbyname'):
        if not x2_model.network_allowed():
            raise X2Error('NETWORK_DENIED', 'network')
    if event == 'socket.bind' and (type(args[1]) is not tuple or args[1][0] != '127.0.0.1'):
        raise X2Error('OFFLINE_BIND_DENIED', 'network')


# 既有审计与测试按此名导入；窗口外语义与离线模式完全一致。
offline_guard = network_guard


def template():
    return {
        'authorization_id': 'X2-B-L1-01',
        'endpoint': 'https://api.example.com/v1/chat/completions',
        'model': 'MODEL_ID',
        'credential_ref': 'env:X2_MODEL_API_KEY',
        'max_requests_total': 60,
        'max_input_tokens_total': 200000,
        'max_output_tokens_total': 30000,
        'max_output_tokens_per_request': 256,
        'max_body_bytes': 16384,
        'timeout_seconds': 60,
        'temperature': 0.8,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description='X2 合成记忆试用：离线回放或单一模型出口')
    parser.add_argument('command', choices=['start', 'status', 'export', 'template'])
    target = parser.add_mutually_exclusive_group(required=False)
    target.add_argument('--new', action='store_true')
    target.add_argument('--fixture', help='仅受管的 32 位 fixture ID')
    mode = parser.add_mutually_exclusive_group(required=False)
    mode.add_argument('--offline', action='store_true')
    mode.add_argument('--model', metavar='CONFIG', help='模型配置 JSON 路径（默认 ~/.life-engine-x2/model.json）')
    parser.add_argument('--character', metavar='FILE', help='可选角色 JSON：{"name": "...", "prompt": "..."}')
    args = parser.parse_args(argv)
    if args.command == 'template':
        print(json.dumps(template(), ensure_ascii=False, indent=2), flush=True)
        return 0
    if not args.offline and not args.model:
        parser.error('需要 --offline 或 --model CONFIG')
    if args.new and args.command != 'start':
        parser.error('--new 只用于 start')
    if args.command != 'start' and not args.fixture:
        parser.error('status/export 需要 --fixture')
    controller = None
    server = None
    try:
        sys.addaudithook(network_guard)
        if args.command != 'start':
            print(json.dumps(offline_report(args.fixture), ensure_ascii=False), flush=True)
            return 0
        model = None
        if args.model:
            config_path = Path(args.model or DEFAULT_CONFIG)
            config = x2_model.ModelConfig.load(config_path)
            ledger = x2_model.Ledger(DEFAULT_HOME / 'ledger' / (config.authorization_id + '.json'), config)
            model = x2_model.ModelClient(config, ledger)
        controller = Controller(args.fixture, model=model,
                                character=load_character(args.character) if args.character else None)
        server = make_server(controller)
        # 口令仅这次终端启动输出；不写文件/access log/诊断导出。
        print(json.dumps(dict(version=VERSION, fixture=controller.identifier,
                              url=server.launch_url, mode=controller.mode),
                         ensure_ascii=False), flush=True)
        server.serve_forever(poll_interval=.1)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        code = error.code if isinstance(error, (X2Error, x2_model.ModelError)) else (
            'FIXTURE_BUSY' if isinstance(error, TimeoutError) else 'OPEN_FAILED')
        print(json.dumps(dict(ok=False, code=code, stage=getattr(error, 'stage', 'open'),
                              detail=getattr(error, 'detail', '')), ensure_ascii=False), flush=True)
        return 1
    finally:
        if server:
            server.server_close()
        if controller:
            controller.close()


if __name__ == '__main__':
    raise SystemExit(main())
