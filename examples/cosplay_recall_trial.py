"""角色扮演回忆录本地试用：扮演 → 退出 → Soul 记得，且知道那是扮演。

全部在系统临时目录里的新建合成实例中进行；不读取现有聊天或角色卡，
不连接模型、宿主或网络。输出固定标记 MODEL_NOT_CONNECTED。
"""
import argparse
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import shutil
import sys
import tempfile
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))

from life_engine import durable
from life_engine import roleplay_recall as recall_lib
from life_engine.config import defaults
from life_engine.domain import (CanonStatus, DefinitionRef, DefinitionVersion, DomainId, IdKind,
                                Principal, Provenance, RealityStatus, Soul, SourceType, Values,
                                World, WorldKind, WorldScope, WorldStatus, WorldTimeline,
                                CharacterDefinition)
from life_engine.memory import (AudienceKind, IdempotencyIdentity, MemoryAudience, MemoryKind,
                                OwnerMemoryContext, SessionMemoryContext)
from life_engine.memory_runtime import MemoryRuntime
from life_engine.memory_sqlite_repository import SQLiteMemoryRepository
from life_engine.world_repository import WorldSnapshot
from life_engine.world_runtime import WorldRuntime
from life_engine.world_sqlite_repository import SQLiteWorldRepository

DAY0 = datetime(2026, 10, 12, 21, 0, tzinfo=timezone.utc)
MARKER = 'LIFE_ENGINE_COSPLAY_RECALL_TRIAL_V1'
LINES = ('我刚进门，外面风很大。',
         '你说的那个旧书铺，我今天路过看了。',
         '明天我要早起，先睡了。')


def output(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))


def safe_sandbox(path):
    root = Path(tempfile.gettempdir()).resolve()
    target = Path(path).absolute()

    def linked(part):
        try:
            return part.is_symlink() or bool(getattr(part.lstat(), 'st_file_attributes', 0) & 0x400)
        except FileNotFoundError:
            return False

    if any(linked(p) for p in (target, *target.parents)):
        raise ValueError('SANDBOX_PATH_REQUIRED: 路径必须是系统临时目录下的非链接子目录')
    target = target.resolve()
    if target == root or root not in target.parents:
        raise ValueError('SANDBOX_PATH_REQUIRED: 路径必须是系统临时目录下的非链接子目录')
    return target


def load(path):
    base = safe_sandbox(path)
    data = json.loads((base / 'trial.json').read_text(encoding='utf-8'))
    if data.get('marker') != MARKER:
        raise ValueError('NOT_COSPLAY_RECALL_SANDBOX')
    return base, data


def save(base, data):
    (base / 'trial.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def db_path(base, data):
    root = base / 'install'
    inst = durable.registry(root)['instances'][data['instance']]
    return root, durable.state_home(root, inst) / 'agents/synthetic/life.db'


def core(base, data):
    root, db = db_path(base, data)
    world_repo = SQLiteWorldRepository(db)
    actor = Principal(DomainId.parse(data['principal']), DomainId.parse(data['owner']))
    world = WorldRuntime(world_repo)
    memory = MemoryRuntime(SQLiteMemoryRepository(root, data['instance'], runtime_id=world_repo.runtime_id))
    return world, memory, actor, db


def scope_of(data, prefix):
    return WorldScope(*(DomainId.parse(data[f'{prefix}_{k}'])
                        for k in ('owner', 'soul', 'world', 'timeline')))


def open_session(world, actor, scope, *, soul_viewer):
    snapshot = world.snapshot(actor, scope.world_id)
    current = next((s for s in snapshot.sessions if s.status.value == 'open'), None)
    if current:
        snapshot = world.exit(actor, scope.world_id, scope.timeline_id, current.session_id,
                              snapshot.world.revision, snapshot.world.writer_epoch)
    opened = world.enter(actor, scope.world_id, scope.timeline_id, None,
                         snapshot.world.revision, snapshot.world.writer_epoch)
    binding = opened.sessions[-1]
    viewer = (MemoryAudience(AudienceKind.SOUL, scope.soul_id) if soul_viewer
              else MemoryAudience(AudienceKind.CHARACTER_INSTANCE, binding.character_instance_id))
    return SessionMemoryContext(actor, scope, binding.session_id, binding.writer_epoch, viewer)


def describe(records):
    return [{'id': str(r.memory_id), 'content': r.content, 'kind': r.kind.value,
             'reality': r.provenance.reality_status.value,
             'source_type': r.provenance.source_type.value,
             'from_world': str(r.provenance.source_world_id) if r.provenance.source_world_id else None}
            for r in records]


def ensure_rp_session(world, actor, rp_scope):
    """返回 RP 会话绑定；没有就进入或继续 cosplay。

    跨进程后旧的 OPEN 会话会被既有 session fence 关闭并把世界置为 SUSPENDED，
    因此这里必须按当前状态选 enter（CREATED）或 resume（SUSPENDED）。
    """
    snapshot = world.snapshot(actor, rp_scope.world_id)
    current = next((s for s in snapshot.sessions if s.status.value == 'open'), None)
    if current:
        return current
    if not snapshot.characters:
        raise ValueError('RP_WORLD_NOT_INSTANTIATED')
    character_id = snapshot.characters[0].character_instance_id
    status = snapshot.world.status.value
    if status not in ('created', 'suspended'):
        raise ValueError(f'RP_WORLD_NOT_JOINABLE: {status}')
    command = world.resume if status == 'suspended' else world.enter
    opened = command(actor, rp_scope.world_id, rp_scope.timeline_id, character_id,
                     snapshot.world.revision, snapshot.world.writer_epoch)
    return opened.sessions[-1]


def command_init(args):
    base = safe_sandbox(args.sandbox) if args.sandbox else Path(tempfile.mkdtemp(prefix='life-engine-cosplay-')).resolve()
    if args.sandbox:
        base.mkdir(parents=False, exist_ok=False)
    host = base / 'synthetic-host'
    host.mkdir()
    cfg = defaults('synthetic')
    cfg['integration'].update(adapter='hermes', host_home=str(host))
    result = durable.create_install(Path(__file__).resolve().parents[1], base / 'install', cfg)
    data = {'marker': MARKER, 'instance': result['instance'], 'character': args.character,
            'played': False, 'recall_id': None, 'accepted': False}
    actor = Principal(DomainId.new(IdKind.PRINCIPAL), DomainId.new(IdKind.OWNER))
    soul = Soul(DomainId.new(IdKind.SOUL), actor.owner_id, DomainId.new(IdKind.WORLD))
    data.update(principal=str(actor.principal_id), owner=str(actor.owner_id), soul=str(soul.soul_id))
    world, memory, actor, db = core(base, data)
    world.register_soul(actor, soul)
    # Soul World：回忆录的归属地。
    soul_scope = WorldScope(actor.owner_id, soul.soul_id, soul.soul_world_id, DomainId.new(IdKind.TIMELINE))
    prov = Provenance(SourceType.OWNER_COMMAND, '试用：Soul 世界', DAY0, actor,
                      RealityStatus.FICTIONAL, CanonStatus.ACCEPTED)
    with world.repository.transaction() as tx:
        tx.add_world(WorldSnapshot(
            World(soul_scope.world_id, soul_scope.owner_id, soul_scope.soul_id,
                  WorldKind.SOUL, prov, WorldStatus.ACTIVE),
            WorldTimeline(soul_scope, prov)))
    # 角色扮演世界：一次 cosplay。
    rp = world.create_roleplay_world(actor, soul.soul_id, DAY0)
    definition = CharacterDefinition(
        DefinitionRef(DomainId.new(IdKind.DEFINITION), DefinitionVersion(1)), actor.owner_id,
        args.character, Values(),
        Provenance(SourceType.IMPORT, '试用：合成角色卡', DAY0, actor,
                   RealityStatus.UNKNOWN, CanonStatus.UNREVIEWED))
    world.register_definition(actor, definition)
    rp = world.instantiate(actor, rp.world.world_id, rp.timeline.scope.timeline_id,
                          definition.reference, rp.world.revision, DAY0)
    for prefix, scope in (('soul', soul_scope), ('rp', rp.timeline.scope)):
        for key in ('owner', 'soul', 'world', 'timeline'):
            data[f'{prefix}_{key}'] = str(getattr(scope, f'{key}_id'))
    save(base, data)
    ensure_rp_session(world, actor, scope_of(data, 'rp'))
    output({'status': 'SYNTHETIC_READY', 'sandbox': str(base), 'character': args.character,
            'next': f'py -3.12 -X utf8 examples/cosplay_recall_trial.py play --sandbox "{base}"'})


def command_play(args):
    base, data = load(args.sandbox)
    world, memory, actor, db = core(base, data)
    if data['played']:
        raise ValueError('ALREADY_PLAYED: 请先 exit-cosplay，或 init 新实例')
    rp_scope = scope_of(data, 'rp')
    rp_open = ensure_rp_session(world, actor, rp_scope)
    viewer = MemoryAudience(AudienceKind.CHARACTER_INSTANCE, rp_open.character_instance_id)
    owner = OwnerMemoryContext(actor, rp_scope)
    for index, line in enumerate(LINES):
        memory.create_owner_memory(
            owner, memory.collection_revision(owner),
            IdempotencyIdentity('cosplay', f'line-{index}'), content=line,
            kind=MemoryKind.EPISODIC,
            provenance=Provenance(SourceType.USER_REPORT, f'cosplay:用户原话 {index+1}',
                                  DAY0 + timedelta(minutes=10 * index), actor,
                                  RealityStatus.USER_CLAIMED, CanonStatus.ACCEPTED,
                                  source_world_id=rp_scope.world_id,
                                  source_timeline_id=rp_scope.timeline_id,
                                  source_session_id=rp_open.session_id),
            audience=(viewer,))
    data['played'] = True
    save(base, data)
    output({'status': 'COSPLAY_PLAYED', 'character': data['character'],
            'rp_world': data['rp_world'], 'lines': list(LINES),
            'note': '这些是角色扮演世界里的对话，尚未进入 Soul'})


def command_exit(args):
    base, data = load(args.sandbox)
    world, memory, actor, db = core(base, data)
    rp_scope = scope_of(data, 'rp')
    soul_scope = scope_of(data, 'soul')
    snapshot = world.snapshot(actor, rp_scope.world_id)
    session = next((s for s in snapshot.sessions if s.status.value == 'open'), None)
    rp_owner = OwnerMemoryContext(actor, rp_scope)
    played = memory.query(rp_owner).records
    if session is not None:
        world.exit(actor, rp_scope.world_id, rp_scope.timeline_id, session.session_id,
                   snapshot.world.revision, snapshot.world.writer_epoch)
    highlights = tuple(r.content[:60] for r in played[:6])
    times = [r.created_at for r in played] or [DAY0]
    source = recall_lib.RecallSource(
        source_scope=rp_scope, character_name=data['character'],
        card_fingerprint='synthetic-' + data['instance'][:12],
        turn_count=len(played), started_at=min(times), ended_at=max(times),
        highlights=highlights)
    soul_owner = OwnerMemoryContext(actor, soul_scope)
    # 幂等槽由"这次扮演的规模与起点"派生：重复 exit 复用同一批数据，
    # 因此不会生成重复回忆录；真的又演了一轮则会得到新槽。
    slot = f'turn-{len(played)}-{min(times).isoformat(timespec="minutes")}'
    receipt = recall_lib.record_recall(
        memory, soul_owner, source,
        identity=IdempotencyIdentity('cosplay-recall', slot), accept=args.accept)
    data['recall_id'] = str(receipt.memory_id)
    data['accepted'] = bool(args.accept)
    save(base, data)
    output({'status': 'COSPLAY_EXITED',
            'recall_memory_id': str(receipt.memory_id),
            'accepted': bool(args.accept),
            'note': ('已接受：现在会进入正常检索' if args.accept
                     else '仍是候选：需要 accept 才进入正常检索'),
            'next': f'py -3.12 -X utf8 examples/cosplay_recall_trial.py recall --sandbox "{base}"'})


def command_accept(args):
    base, data = load(args.sandbox)
    world, memory, actor, db = core(base, data)
    if not data.get('recall_id'):
        raise ValueError('NO_RECALL: 请先 exit-cosplay')
    if data.get('accepted'):
        return output({'status': 'ALREADY_ACCEPTED', 'recall_memory_id': data['recall_id']})
    soul_owner = OwnerMemoryContext(actor, scope_of(data, 'soul'))
    receipt = memory.accept_memory(
        soul_owner, DomainId.parse(data['recall_id']),
        memory.collection_revision(soul_owner),
        IdempotencyIdentity('cosplay-accept', uuid4().hex))
    data['recall_id'] = str(receipt.memory_id)
    data['accepted'] = True
    save(base, data)
    output({'status': 'ACCEPTED', 'recall_memory_id': str(receipt.memory_id)})


def command_recall(args):
    base, data = load(args.sandbox)
    world, memory, actor, db = core(base, data)
    soul_scope = scope_of(data, 'soul')
    view = open_session(world, actor, soul_scope, soul_viewer=True)
    records = memory.query(view).records
    output({'status': 'SOUL_RECALL', 'sandbox': str(base),
            'new_session': str(view.session_id),
            'user_message': args.message,
            'soul_memories': describe(records),
            'roleplay_boundary': recall_lib.BOUNDARY,
            'model': 'MODEL_NOT_CONNECTED',
            'note': ('Soul 会话里能看到这段扮演经历，且标记为虚构共同经历；'
                     '它不会被当成真实发生过的事。')})


def command_forget(args):
    base, data = load(args.sandbox)
    world, memory, actor, db = core(base, data)
    soul_owner = OwnerMemoryContext(actor, scope_of(data, 'soul'))
    removed = []
    for record in memory.query(soul_owner).records:
        if recall_lib.is_recall(record):
            memory.delete_memory(soul_owner, record.memory_id,
                                 memory.collection_revision(soul_owner),
                                 IdempotencyIdentity('cosplay-forget', uuid4().hex))
            removed.append(str(record.memory_id))
    data['recall_id'] = None
    data['accepted'] = False
    save(base, data)
    output({'status': 'FORGOTTEN', 'removed': removed,
            'normal_query': describe(memory.query(soul_owner).records)})


def command_status(args):
    base, data = load(args.sandbox)
    world, memory, actor, db = core(base, data)
    rp_owner = OwnerMemoryContext(actor, scope_of(data, 'rp'))
    soul_owner = OwnerMemoryContext(actor, scope_of(data, 'soul'))
    output({'status': 'STATUS', 'character': data['character'],
            'played': data['played'], 'accepted': data.get('accepted', False),
            'rp_world_memories': describe(memory.query(rp_owner).records),
            'soul_world_memories': describe(memory.query(soul_owner).records),
            'model': 'MODEL_NOT_CONNECTED'})


def command_reset(args):
    base, data = load(args.sandbox)
    shutil.rmtree(base)
    output({'status': 'SYNTHETIC_SANDBOX_REMOVED', 'sandbox': str(base)})


def main():
    parser = argparse.ArgumentParser(description='角色扮演回忆录本地试用')
    parser.add_argument('command', choices=['init', 'play', 'exit-cosplay', 'accept', 'recall',
                                            'forget', 'status', 'reset'])
    parser.add_argument('--sandbox', help='系统临时目录下的试用实例路径')
    parser.add_argument('--character', default='合成角色', help='合成的角色显示名')
    parser.add_argument('--message', default='你还记得上次扮的那个人吗？')
    parser.add_argument('--accept', action='store_true', help='退出时直接接受回忆录')
    args = parser.parse_args()
    if args.command != 'init' and not args.sandbox:
        parser.error('此命令需要 --sandbox')
    table = {'init': command_init, 'play': command_play, 'exit-cosplay': command_exit,
             'accept': command_accept, 'recall': command_recall, 'forget': command_forget,
             'status': command_status, 'reset': command_reset}
    try:
        table[args.command](args)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f'{type(exc).__name__}: {exc}\n')


if __name__ == '__main__':
    main()
