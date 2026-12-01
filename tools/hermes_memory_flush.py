"""手动汇总已登记角色的待处理轮次；不启动 Hermes，也不创建 store。"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))
sys.path.insert(0, str(ROOT / 'runtime'))

from recall_service import RecallCursorError, RecallService, STATE_VERSION  # noqa: E402
from life_engine.memory_repository import MemoryFailure, MemoryRuntimeError  # noqa: E402


class FlushError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


class FlushArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse 的 message 可能包含路径/正文；只由 main 输出固定失败码。
        raise FlushError('ARGUMENT_INVALID')


def existing_service(root, profile):
    """只打开现有布局；缺失或旧版布局不由此命令初始化、迁移。"""
    state_path = root / 'state.json'
    if not state_path.is_file() or not (root / 'install').is_dir():
        raise FlushError('STORE_NOT_INITIALIZED')
    if not profile.is_dir():
        raise FlushError('PROFILE_NOT_FOUND')
    if not profile.name or len(profile.name) > 64:
        raise FlushError('CHARACTER_KEY_INVALID')
    try:
        state = json.loads(state_path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        raise FlushError('STORE_STATE_INVALID') from None
    if not isinstance(state, dict) or state.get('version') != STATE_VERSION:
        raise FlushError('STORE_VERSION_UNSUPPORTED')
    characters = state.get('characters')
    if not isinstance(characters, dict) or profile.name not in characters:
        raise FlushError('CHARACTER_NOT_REGISTERED')
    character = characters[profile.name]
    if (not isinstance(character, dict)
            or not all(state.get(key) for key in
                       ('principal', 'owner', 'soul', 'soul_owner', 'soul_soul',
                        'soul_world', 'soul_timeline'))
            or not all(character.get('rp_' + key) for key in
                       ('owner', 'soul', 'world', 'timeline'))):
        raise FlushError('STORE_STATE_INVALID')
    return RecallService(ROOT / 'runtime', root, profile,
                         character.get('name', ''), character_key=profile.name)


def main(argv=None):
    parser = FlushArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--root', required=True, help='已有回忆数据根；不自动创建')
    parser.add_argument('--profile-home', required=True, help='已登记角色的 Profile 目录')
    parser.add_argument('--accept', action='store_true',
                        help='显式接受新回忆录；不指定时只登记候选，不进入正常召回')
    try:
        args = parser.parse_args(argv)
        if not args.root.strip() or not args.profile_home.strip():
            raise FlushError('ARGUMENT_INVALID')
        service = existing_service(Path(args.root).expanduser(),
                                   Path(args.profile_home).expanduser())
        receipt = service.flush_recall(accept=args.accept)
        result = {'ok': True, 'status': 'FLUSHED' if receipt else 'NO_PENDING_TURNS',
                  'character_key': service.character_key,
                  'memory_id': str(receipt.memory_id) if receipt else None,
                  'requested_canon_status': ('accepted' if args.accept else 'candidate') if receipt else None,
                  'reality_status': 'fictional_shared_experience' if receipt else None}
    except FlushError as exc:
        code = exc.code
        result = {'ok': False, 'failure_code': (code if type(code) is str and code in (
            'ARGUMENT_INVALID', 'STORE_NOT_INITIALIZED', 'PROFILE_NOT_FOUND',
            'CHARACTER_KEY_INVALID', 'STORE_STATE_INVALID', 'STORE_VERSION_UNSUPPORTED',
            'CHARACTER_NOT_REGISTERED') else 'FLUSH_FAILED')}
    except RecallCursorError:
        result = {'ok': False, 'failure_code': 'CURSOR_INVALID'}
    except MemoryRuntimeError as exc:
        code = getattr(exc, 'code', None)
        result = {'ok': False, 'failure_code': (code.value if type(code) is MemoryFailure and code in (
                                               MemoryFailure.QUERY_INCOMPLETE, MemoryFailure.HISTORY_NOT_APPEND_ONLY,
                                               MemoryFailure.IDEMPOTENCY_CONFLICT)
                                               else 'FLUSH_FAILED')}
    except Exception:  # 不把数据正文、路径或底层异常回显到终端。
        result = {'ok': False, 'failure_code': 'FLUSH_FAILED'}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
