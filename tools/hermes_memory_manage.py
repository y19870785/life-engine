"""按显式目标查看/接受已登记角色的 Soul 回忆候选；本地可信管理入口。"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))

from hermes_memory_flush import existing_service, FlushError  # noqa: E402
from life_engine.domain import CanonStatus, DomainId, IdKind, RealityStatus, SourceType  # noqa: E402
from life_engine.memory import (AudienceKind, IdempotencyIdentity, MemoryAudience, MemoryCollectionRevision,
                                MemoryKind, MemoryLifecycle)  # noqa: E402
from life_engine.memory_repository import MemoryFailure, MemoryRuntimeError  # noqa: E402

FLUSH_CODES = frozenset({'STORE_NOT_INITIALIZED', 'PROFILE_NOT_FOUND', 'CHARACTER_KEY_INVALID',
                         'STORE_STATE_INVALID', 'STORE_VERSION_UNSUPPORTED', 'CHARACTER_NOT_REGISTERED'})


class ManagementError(Exception):
    """只携带本工具固定失败码。"""
    def __init__(self, code):
        self.code = code
        super().__init__(code)


class _Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('allow_abbrev', False)
        super().__init__(*args, **kwargs)

    def error(self, message):
        raise ManagementError('ARGUMENT_INVALID')


def _arguments(argv):
    parser = _Parser(prog='hermes_memory_manage', description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('inspect', 'accept'):
        command = commands.add_parser(name)
        command.add_argument('--root', required=True, help='已有 store；不初始化或迁移')
        command.add_argument('--profile-home', required=True, help='已有角色目录；按 basename 登记')
        command.add_argument('--memory-id', required=True, help='明确的规范 Memory UUID4')
        if name == 'accept':
            command.add_argument('--expected-revision', required=True, help='首次写入的 Soul 集合修订')
    args = parser.parse_args(argv)
    try:
        if not args.root.strip() or not args.profile_home.strip():
            raise ValueError()
        args.target = DomainId.parse(args.memory_id)
        if args.target.kind is not IdKind.MEMORY:
            raise ValueError()
        if args.command == 'accept':
            raw = args.expected_revision
            if not raw or not all('0' <= char <= '9' for char in raw):
                raise ValueError()
            significant = raw.lstrip('0') or '0'
            if len(significant) > 19 or int(significant) > (1 << 63) - 1:
                raise ValueError()
            args.revision = MemoryCollectionRevision(int(significant))
    except ValueError:
        raise ManagementError('ARGUMENT_INVALID') from None
    return args


def _bound_target(record, service):
    """只绑定已授权 Soul 与指定角色来源；不查源 World 当前存在性。"""
    provenance = record.provenance
    if (record.scope != service._soul_owner.scope
            or provenance.source_type is not SourceType.ROLEPLAY_RECALL
            or provenance.reality_status is not RealityStatus.FICTIONAL_SHARED_EXPERIENCE
            or record.kind is not MemoryKind.SHARED_EXPERIENCE
            or record.audience != (MemoryAudience(AudienceKind.SOUL, service._soul_owner.scope.soul_id),)
            or provenance.source_world_id != service._rp_owner.scope.world_id
            or provenance.source_timeline_id != service._rp_owner.scope.timeline_id):
        raise ManagementError('TARGET_NOT_AVAILABLE')


def _execute(args):
    service = existing_service(Path(args.root).expanduser(), Path(args.profile_home).expanduser())
    service.ensure()
    memory, owner = service._memory, service._soul_owner
    target = memory.get_memory(owner, args.target, history=True)
    _bound_target(target, service)
    if args.command == 'inspect':
        return {'ok': True, 'memory_id': str(target.memory_id), 'character_key': service.character_key,
                'canon_status': target.provenance.canon_status.value, 'lifecycle': target.lifecycle.value,
                'source_type': target.provenance.source_type.value,
                'reality_status': target.provenance.reality_status.value,
                'collection_revision': memory.collection_revision(owner).value,
                'superseded_by': str(target.superseded_by) if target.superseded_by else None}
    if (target.provenance.canon_status is not CanonStatus.CANDIDATE
            or target.lifecycle not in (MemoryLifecycle.LIVE, MemoryLifecycle.SUPERSEDED)):
        raise ManagementError('TARGET_NOT_AVAILABLE')
    receipt = memory.accept_memory(owner, args.target, args.revision,
                                   IdempotencyIdentity('hermes-recall-management', 'accept:' + str(args.target)))
    result = memory.get_memory(owner, receipt.memory_id)
    _bound_target(result, service)
    if (result.provenance.canon_status is not CanonStatus.ACCEPTED
            or result.lifecycle is not MemoryLifecycle.LIVE or result.predecessor != args.target):
        raise ManagementError('TARGET_NOT_AVAILABLE')
    return {'ok': True, 'requested_memory_id': str(args.target), 'resulting_memory_id': str(result.memory_id),
            'revision': receipt.revision.value, 'canon_status': 'accepted',
            'reality_status': 'fictional_shared_experience'}


def main(argv=None):
    try:
        result = _execute(_arguments(argv))
    except ManagementError as exc:
        code = exc.code if type(exc.code) is str and exc.code in {'ARGUMENT_INVALID', 'TARGET_NOT_AVAILABLE'} else 'MANAGEMENT_FAILED'
        result = {'ok': False, 'failure_code': code}
    except FlushError as exc:
        code = exc.code if type(exc.code) is str and exc.code in FLUSH_CODES else 'MANAGEMENT_FAILED'
        result = {'ok': False, 'failure_code': code}
    except MemoryRuntimeError as exc:
        code = getattr(exc, 'code', None)
        failure = 'MANAGEMENT_FAILED'
        if type(code) is MemoryFailure:
            if code in (MemoryFailure.REVISION_CONFLICT, MemoryFailure.IDEMPOTENCY_CONFLICT):
                failure = code.value
            elif code is MemoryFailure.NOT_AVAILABLE:
                failure = 'TARGET_NOT_AVAILABLE'
        result = {'ok': False, 'failure_code': failure}
    except Exception:
        result = {'ok': False, 'failure_code': 'MANAGEMENT_FAILED'}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
