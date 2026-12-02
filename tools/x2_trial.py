"""一条命令开始试用：准备配置、取密钥、启动本地页面。

默认使用**归档存储**（`~/.life-engine-x2/companion/<id>`）：同一个 `--name`
每次启动都会接着上次的记录，而不是每次新建。`--new` 会把旧存储移到 `.bak-*`
再新建，不删除任何东西。

不做任何自动配置发现：端点/模型来自 `~/.life-engine-x2/model.json`，
密钥只从环境变量 `X2_MODEL_API_KEY` 或本次终端输入获得，不写盘、不进日志。
"""
import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'runtime')]

from experience_x2 import DEFAULT_CONFIG, DEFAULT_HOME, load_character, network_guard, template
from x2_runtime import Controller, X2Error, VERSION, companion_path, upgrade_companion
from x2_web import make_server
import x2_model

DEEPSEEK_DEFAULTS = {'endpoint': 'https://api.deepseek.com/v1/chat/completions', 'model': 'deepseek-chat'}
NAME_LIMIT = 40


def companion_id(name):
    """名字到存储 id：同一个名字永远指向同一份记忆。"""
    if type(name) is not str or not name.strip() or len(name) > NAME_LIMIT:
        raise X2Error('COMPANION_NAME_INVALID', 'open')
    return hashlib.sha256(('x2-companion:' + name.strip()).encode('utf-8')).hexdigest()[:32]


def prepare_config(path, requested):
    """配置不存在就写一份可用模板；已存在就不覆盖。"""
    if path.is_file():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    values = template()
    if requested == 'deepseek':
        values.update(DEEPSEEK_DEFAULTS)
    path.write_text(json.dumps(values, ensure_ascii=False, indent=2), encoding='utf-8')
    return True


def retire_store(identifier):
    """把旧存储改名留档；不删除、不覆盖。"""
    path = companion_path(identifier)
    if not path.is_dir():
        return None
    target = path.with_name(identifier + '.bak-' + time.strftime('%Y%m%d_%H%M%S'))
    path.rename(target)
    return target


def main(argv=None):
    parser = argparse.ArgumentParser(description='X2 一条命令试用（真实模型 + 跨会话记忆）')
    parser.add_argument('--config', default=str(DEFAULT_CONFIG))
    parser.add_argument('--character', help='可选角色：{"name","prompt"} 简易 JSON，或 Life Engine 角色卡计划 JSON')
    parser.add_argument('--provider', choices=['deepseek', 'custom'], default='deepseek',
                        help='新建配置时填哪一组端点/模型默认值')
    parser.add_argument('--name', default='default', help='角色存储名；同名即同一段关系')
    parser.add_argument('--new', action='store_true', help='把同名旧存储移到 .bak-* 后新建')
    parser.add_argument('--upgrade', action='store_true', help='把同名存储的运行时升级到当前代码（保留记忆）后退出')
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args(argv)
    config_path = Path(args.config).expanduser()
    created = prepare_config(config_path, args.provider)
    identifier = companion_id(args.name)

    if args.upgrade:
        try:
            upgrade_companion(identifier)
            print(json.dumps(dict(ok=True, code='UPGRADED', store=identifier), ensure_ascii=False), flush=True)
            return 0
        except X2Error as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False), flush=True)
            return 1
    if args.new:
        retired = retire_store(identifier)
        if retired:
            print('旧存储已留档：' + str(retired), flush=True)

    if created:
        print('已生成配置：' + str(config_path))
        print('请确认 endpoint / model / 上限后重新运行；本次先按默认值继续。')
    if not os.environ.get('X2_MODEL_API_KEY'):
        print('需要模型密钥。它只进入本次进程的环境变量，不写盘、不进日志。')
        key = getpass.getpass('粘贴 API Key（输入不显示）: ').strip()
        if not key:
            print(json.dumps({'ok': False, 'code': 'MODEL_CREDENTIAL_MISSING'}, ensure_ascii=False))
            return 1
        os.environ['X2_MODEL_API_KEY'] = key

    controller = server = None
    try:
        sys.addaudithook(network_guard)
        config = x2_model.ModelConfig.load(config_path)
        ledger = x2_model.Ledger(DEFAULT_HOME / 'ledger' / (config.authorization_id + '.json'), config)
        model = x2_model.ModelClient(config, ledger)
        character = load_character(args.character) if args.character else None
        controller = Controller(identifier, model=model, character=character, portable=True)
        server = make_server(controller)
        view = controller.view()
        print(json.dumps(dict(version=VERSION, store=controller.identifier, name=args.name,
                              resumed=controller.resumed, storage=controller.storage,
                              sessions=view['sessions'], phase=view['phase'],
                              recalls=len(view['recalls']), mode=controller.mode,
                              model=config.model, url=server.launch_url,
                              budget=dict(requests=config.max_requests_total,
                                          input_tokens=config.max_input_tokens_total,
                                          output_tokens=config.max_output_tokens_total)),
                         ensure_ascii=False), flush=True)
        if controller.resumed:
            print('接着上次的记录（已有 %d 段扮演、%d 条已接受回忆）。'
                  % (view['sessions'], len(view['recalls'])), flush=True)
        else:
            print('已新建这段关系。下次用同样的 --name 启动就会接着它。', flush=True)
        print('在浏览器里打开上面的完整地址（含 #号后面的口令）。按 Ctrl+C 停止。', flush=True)
        if not args.no_browser:
            try:
                import webbrowser
                webbrowser.open(server.launch_url)
            except Exception:
                pass
        server.serve_forever(poll_interval=.1)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        code = error.code if isinstance(error, (X2Error, x2_model.ModelError)) else 'OPEN_FAILED'
        print(json.dumps(dict(ok=False, code=code, stage=getattr(error, 'stage', 'open')),
                         ensure_ascii=False), flush=True)
        return 1
    finally:
        if server:
            server.server_close()
        if controller:
            controller.close()


if __name__ == '__main__':
    raise SystemExit(main())
