"""CEE 命令行：手工验证与实验脚本用。不调模型，proposal 从文件读入。"""
import argparse
import json
import sys
from datetime import datetime, timezone

from .domain import (Actor, CeeError, EvolutionOp, EventKind, ExperienceEvent, OpAction,
                     ProposalSource, Reality, Scope)
from .retriever import retrieve
from .store import Store
from .validator import validate_owner_retract, validate_proposal, validate_transition
from .reflector import reflect
from .prompt import build_context


def _now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _store(args):
    if not args.root:
        raise CeeError('CEE_ROOT_MISSING')
    return Store(args.root)


def cmd_add_event(args):
    store = _store(args)
    event = ExperienceEvent(event_id=store.next_event_id(), agent_id=args.agent,
                            session_id=args.session, timestamp=_now(),
                            actor=Actor(args.actor), kind=EventKind(args.kind),
                            content=args.content, reality=Reality(args.reality))
    store.append_event(event)
    print(json.dumps(event.to_dict(), ensure_ascii=False))
    return 0


def cmd_state(args):
    store = _store(args)
    state = store.state()
    for key in sorted(state):
        print(json.dumps(state[key].to_dict(), ensure_ascii=False))
    return 0


def cmd_replay(args):
    store = _store(args)
    state = store.replay(up_to=args.up_to)
    print(json.dumps({'count': len(state)}, ensure_ascii=False))
    return 0


def cmd_submit(args):
    store = _store(args)
    from pathlib import Path
    proposal = json.loads(Path(args.proposal).read_text(encoding='utf-8-sig'))
    events = store.events()
    records = store.state()
    action, payload = validate_proposal(proposal, events, records, args.agent,
                                        today_creates=args.today_creates, now=_now(),
                                        model_id=args.model)
    if action == 'noop':
        print(json.dumps({'action': 'noop', **payload}, ensure_ascii=False))
        return 0
    record = payload['record']
    seq = store.next_op_seq()
    op = EvolutionOp(op_seq=seq, action=payload['action'], target=record.cognition_id,
                     source=payload['source'], model_id=args.model,
                     rationale=payload['rationale'], record=dict(record.to_dict()))
    store.append_op(op)
    print(json.dumps(op.to_dict(), ensure_ascii=False))
    return 0


def cmd_retract(args):
    store = _store(args)
    record = validate_owner_retract(store.state(), args.id)
    op = EvolutionOp(op_seq=store.next_op_seq(), action=OpAction.RETRACT, target=record.cognition_id,
                     source=ProposalSource.OWNER, rationale=args.reason)
    store.append_op(op)
    print(json.dumps(op.to_dict(), ensure_ascii=False))
    return 0


def cmd_transition(args):
    store = _store(args)
    record, action = validate_transition(store.state(), args.id, args.action)
    op = EvolutionOp(op_seq=store.next_op_seq(), action=action, target=record.cognition_id,
                     source=ProposalSource.OWNER, rationale=args.reason)
    store.append_op(op)
    print(json.dumps(op.to_dict(), ensure_ascii=False))
    return 0


def cmd_retrieve(args):
    store = _store(args)
    scope = Scope(args.scope) if args.scope else None
    selected = retrieve(store.state().values(), args.query, scope=scope)
    for record, value in selected:
        print(json.dumps({'cognition_id': record.cognition_id, 'score': round(value, 3),
                          'claim': record.claim, 'status': record.status.value,
                          'tags': list(record.context_tags)}, ensure_ascii=False))
    return 0



def cmd_reflect(args):
    store = _store(args)
    if args.fake:
        from .adapters.file_model import FileModel
        model = FileModel(args.fake)
    elif args.config:
        from .adapters.x2_model_adapter import make_port
        model = make_port(args.config)
    else:
        raise CeeError('CEE_MODEL_MISSING')
    events = store.events()[-args.window:]
    result = reflect(store, args.agent, model, events, session_ended=args.session_ended,
                     explicit=args.explicit)
    print(json.dumps(result, ensure_ascii=False))
    return 0


def cmd_inject(args):
    store = _store(args)
    scope = Scope(args.scope) if args.scope else None
    text = build_context(store.state().values(), args.query, scope=scope)
    print(text if text else '(无匹配认知)')
    return 0


def cmd_experiment(args):
    from .experiment import load_fixture, run_matrix, summarize, write_report

    fixture = load_fixture(args.fixture)
    if args.dry_run:
        class DryRun:
            name = 'dry-run'

            def complete(self, messages):
                return 'DRY_RUN'

        model, started = DryRun(), False
    elif args.config:
        from .adapters.x2_model_adapter import make_port
        model, started = make_port(args.config), True
    else:
        raise CeeError('CEE_MODEL_MISSING')
    version = str(fixture.get('version') or '')
    if version.startswith('CEE-EVAL-02'):
        from pathlib import Path
        from .experiment_v2 import run_matrix_v2, summarize as summarize_v2, write_report as write_v2
        results = run_matrix_v2(model, fixture, args.out,
                                blind_path=str(Path(args.out) / 'blind.json'))
        summary = summarize_v2(results, model_started=started)
        write_v2(results, summary, args.out)
    else:
        results = run_matrix(model, fixture, args.out)
        summary = summarize(results, model_started=started)
        write_report(results, summary, args.out)
    print(json.dumps(summary, ensure_ascii=False))
    return 0

def main(argv=None):
    parser = argparse.ArgumentParser(prog='cee', description='认知演化引擎（离线）')
    parser.add_argument('--root', default=None, help='agent 的 CEE 目录（experiment 不需要）')
    sub = parser.add_subparsers(dest='command', required=True)

    add = sub.add_parser('add-event')
    add.add_argument('--agent', required=True)
    add.add_argument('--session', default='sess-local')
    add.add_argument('--actor', default='user', choices=[item.value for item in Actor])
    add.add_argument('--kind', default='utterance', choices=[item.value for item in EventKind])
    add.add_argument('--content', required=True)
    add.add_argument('--reality', default='USER_CLAIMED', choices=[item.value for item in Reality])
    add.set_defaults(func=cmd_add_event)

    state = sub.add_parser('state')
    state.set_defaults(func=cmd_state)

    replay = sub.add_parser('replay')
    replay.add_argument('--up-to', type=int, default=None)
    replay.set_defaults(func=cmd_replay)

    submit = sub.add_parser('submit')
    submit.add_argument('--proposal', required=True)
    submit.add_argument('--agent', required=True)
    submit.add_argument('--model', default='manual')
    submit.add_argument('--today-creates', type=int, default=0)
    submit.set_defaults(func=cmd_submit)

    retract = sub.add_parser('retract')
    retract.add_argument('--id', required=True)
    retract.add_argument('--reason', default='')
    retract.set_defaults(func=cmd_retract)

    transition = sub.add_parser('transition')
    transition.add_argument('--id', required=True)
    transition.add_argument('--action', required=True, choices=['confirm', 'contest', 'expire'])
    transition.add_argument('--reason', default='')
    transition.set_defaults(func=cmd_transition)

    reflect_cmd = sub.add_parser('reflect')
    reflect_cmd.add_argument('--agent', required=True)
    reflect_cmd.add_argument('--fake', help='离线：从文件读取模型回复')
    reflect_cmd.add_argument('--config', help='真实模型配置（走 x2_model 适配器）')
    reflect_cmd.add_argument('--window', type=int, default=10)
    reflect_cmd.add_argument('--session-ended', action='store_true')
    reflect_cmd.add_argument('--explicit', action='store_true')
    reflect_cmd.set_defaults(func=cmd_reflect)

    inject = sub.add_parser('inject')
    inject.add_argument('--query', required=True)
    inject.add_argument('--scope', default=None)
    inject.set_defaults(func=cmd_inject)

    experiment = sub.add_parser('experiment')
    experiment.add_argument('--fixture', required=True)
    experiment.add_argument('--out', required=True)
    experiment.add_argument('--dry-run', action='store_true', help='只验证流程，不调真实模型')
    experiment.add_argument('--config', help='真实模型配置（走 x2_model 适配器）')
    experiment.set_defaults(func=cmd_experiment)

    lookup = sub.add_parser('retrieve')
    lookup.add_argument('--query', required=True)
    lookup.add_argument('--scope', default=None)
    lookup.set_defaults(func=cmd_retrieve)

    args = parser.parse_args(argv)
    if not hasattr(args, 'func'):
        parser.error('missing command')
    try:
        return args.func(args)
    except CeeError as error:
        print(json.dumps({'ok': False, 'code': error.code, 'detail': error.detail},
                         ensure_ascii=False))
        return 1


if __name__ == '__main__':
    sys.exit(main())
