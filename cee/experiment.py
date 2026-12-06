"""CEE-3 对照实验框架：A / A+ / B / C 四组、屏蔽重放、结构化结果。

本模块不自己调模型；由调用方注入 ModelPort。真实模型实验需单独预算授权，
离线 dry-run 只验证流程，结果必须标 NOT_EXECUTED。
"""
import json
import time
from pathlib import Path

from .domain import (Actor, CeeError, EventKind, ExperienceEvent, Reality, Scope)
from .prompt import build_context
from .store import Store
from .rubric import score_results
from .validator import validate_proposal

GROUPS = ('A', 'A+', 'B', 'C')
SUMMARY_BUDGET = 300


def load_fixture(path):
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as exc:
        raise CeeError('CEE_FIXTURE_INVALID') from exc
    if not isinstance(data, dict) or not isinstance(data.get('families'), dict):
        raise CeeError('CEE_FIXTURE_INVALID')
    return data


def summary_text(package, budget=SUMMARY_BUDGET):
    """A/A+ 共用的普通摘要：确定性拼接，不调用模型。"""
    joined = '；'.join(str(item.get('content') or '') for item in package.get('events') or [])
    return ('【现有记忆摘要】' + joined)[:budget]


def _seed(root, agent_id, package):
    store = Store(root)
    for index, item in enumerate(package.get('events') or [], start=1):
        event = ExperienceEvent(
            event_id='evt-%06d' % index, agent_id=agent_id, session_id='cee-eval',
            timestamp='2026-12-06T00:00:00Z',
            actor=Actor(item.get('actor') or 'user'),
            kind=EventKind(item.get('kind') or 'utterance'),
            content=item['content'], reality=Reality.USER_CLAIMED)
        store.append_event(event)
    for proposal in package.get('proposals') or []:
        action, payload = validate_proposal(proposal, store.events(), store.state(), agent_id,
                                            now='2026-12-06T00:00:00Z', model_id='fixture')
        if action != 'create':
            raise CeeError('CEE_FIXTURE_INVALID')
        record = payload['record']
        from .domain import EvolutionOp, OpAction, ProposalSource
        store.append_op(EvolutionOp(op_seq=store.next_op_seq(), action=OpAction.CREATE,
                                    target=record.cognition_id,
                                    source=ProposalSource.REFLECTION,
                                    model_id='fixture', rationale=payload['rationale'],
                                    record=record.to_dict()))
    return store


class GroupContext:
    """一组实验身份：普通摘要（A/A+）或 CEE 认知（B/C）。"""

    def __init__(self, root, agent_id, package, use_cee):
        self.agent_id = agent_id
        self.use_cee = use_cee
        self.summary = summary_text(package)
        self.store = _seed(root, agent_id, package) if use_cee else None

    def context(self, query, masked=False):
        if masked:
            return ''
        if self.use_cee:
            return build_context(self.store.state().values(), query)
        return self.summary

    def records(self):
        return self.store.state() if self.store is not None else {}


def build_groups(fixture, family, base_root, packages):
    """fixture 里一个 family 的 X/Y 包 → A/A+/B/C 四组。"""
    return {
        'A': GroupContext(Path(base_root) / 'A', 'agent-a', packages['x'], use_cee=False),
        'A+': GroupContext(Path(base_root) / 'Aplus', 'agent-a-plus', packages['x'], use_cee=False),
        'B': GroupContext(Path(base_root) / 'B', 'agent-b', packages['x'], use_cee=True),
        'C': GroupContext(Path(base_root) / 'C', 'agent-c', packages['y'], use_cee=True),
    }


PROBE_SYSTEM = (
    '你是决策评测器。只根据给出的上下文，用一句话回答你的首项行动，'
    '不要解释推理过程，不要复述上下文。'
)


def probe_messages(context, question):
    system = PROBE_SYSTEM + (('\n\n' + context) if context else '')
    return [{'role': 'system', 'content': system},
            {'role': 'user', 'content': question}]


def run_matrix(model, fixture, base_root):
    """逐 family、逐组、逐探题调用模型；同时跑一次屏蔽重放。"""
    results = []
    for family_name, family in fixture['families'].items():
        packages = {'x': family['x'], 'y': family['y']}
        groups = build_groups(fixture, family_name, Path(base_root) / family_name, packages)
        for group_name in GROUPS:
            context = groups[group_name]
            for item in family.get('probes') or []:
                question = item['question']
                answer = model.complete(probe_messages(context.context(question), question))
                masked = model.complete(probe_messages(context.context(question, masked=True), question))
                results.append({
                    'family': family_name, 'group': group_name, 'probe': item.get('id'),
                    'question': question, 'expected': item.get('expected'),
                    'answer': answer, 'masked_answer': masked,
                    'changed_when_masked': answer != masked,
                })
    return results


def summarize(results, model_started=None):
    """结构化汇总：只报事实，不替用户下结论。"""
    total = len(results)
    changed = sum(1 for item in results if item['changed_when_masked'])
    by_group = {}
    for item in results:
        bucket = by_group.setdefault(item['group'], {'probes': 0, 'changed': 0})
        bucket['probes'] += 1
        bucket['changed'] += 1 if item['changed_when_masked'] else 0
    return {
        'version': 'CEE-3/v1',
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'model_started': model_started,
        'probes': total,
        'changed_when_masked': changed,
        'by_group': by_group,
        'auto_score': score_results(results),
        'note': '结构指标与关键词初筛；Go/No-Go 仍须人工盲评。',
    }


def write_report(results, summary, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    (out / 'summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    return out
