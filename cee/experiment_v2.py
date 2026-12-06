"""CEE-3 v2 实验：A 原始记忆 / A+ 等预算结构化摘要 / B CEE(X) / C CEE(Y)。

修复 v1 的三处失真：A 与 A+ 同构、B/C 上下文缺证据段、空上下文时的假"改变"。
"""
from pathlib import Path

from .evaluate import blind_export, summarize_v2
from .experiment import _seed, probe_messages
from .prompt import build_context

BASE_BUDGET = 300


def _user_events(package):
    return [item for item in package.get('events') or []
            if (item.get('actor') or 'user') == 'user']


def raw_memory(package, budget=BASE_BUDGET):
    """A：普通记忆，原始拼接，无结构。"""
    text = '；'.join(str(item.get('content') or '') for item in _user_events(package))
    return ('【现有记忆】' + text)[:budget]


def structured_memory(package, budget=BASE_BUDGET):
    """A+：等预算摘要，保留发言者与结构。"""
    parts = ['用户：' + str(item.get('content') or '') for item in _user_events(package)]
    return ('【现有记忆摘要】' + '；'.join(parts))[:budget]


def evidence_block(package):
    """一阶原话证据段（CEE-0 §8）。"""
    rows = ['用户：' + str(item.get('content') or '') for item in _user_events(package)][-2:]
    return '【用户原话证据】\n' + '\n'.join(rows)


class Variant:
    def __init__(self, root, agent_id, package, mode):
        self.mode = mode
        self.package = package
        self.store = _seed(root, agent_id, package) if mode == 'cee' else None

    def cognition(self, question):
        if self.store is None:
            return ''
        return build_context(self.store.state().values(), question)

    def context(self, question, budget=BASE_BUDGET):
        if self.mode == 'raw':
            return raw_memory(self.package, budget)
        if self.mode == 'summary':
            return structured_memory(self.package, budget)
        evidence = evidence_block(self.package)
        cognition = self.cognition(question)
        return evidence + (('\n' + cognition) if cognition else '')

    def masked_context(self):
        return evidence_block(self.package) if self.mode == 'cee' else ''


def run_matrix_v2(model, fixture, base_root, blind_path=None):
    results = []
    for family_name, family in fixture['families'].items():
        root = Path(base_root) / family_name
        x = Variant(root / 'x', 'agent-x', family['x'], 'cee')
        y = Variant(root / 'y', 'agent-y', family['y'], 'cee')
        groups = {'A': (x, 'raw'), 'A+': (x, 'summary'),
                  'B': (x, 'cee'), 'C': (y, 'cee')}
        for probe_x in family['x'].get('probes') or []:
            probe_id = probe_x.get('id')
            probe_y = next((item for item in family['y'].get('probes') or []
                            if item.get('id') == probe_id), probe_x)
            b_context = groups['B'][0].context(probe_x['question'])
            budget = max(1, len(b_context))
            for group_name, (variant, mode) in groups.items():
                probe = probe_y if group_name == 'C' else probe_x
                question = probe['question']
                context = variant.context(question, budget)
                cognition = variant.cognition(question) if mode == 'cee' else ''
                masked = variant.masked_context()
                answer = model.complete(probe_messages(context, question))
                masked_answer = model.complete(probe_messages(masked, question))
                changed = None
                if mode == 'cee' and cognition:
                    changed = answer != masked_answer
                results.append({
                    'family': family_name, 'group': group_name, 'probe': probe_id,
                    'question': question, 'accept': list(probe.get('accept') or []),
                    'context': context, 'context_len': len(context),
                    'cognition_len': len(cognition),
                    'answer': answer, 'masked_answer': masked_answer,
                    'changed_when_masked': changed,
                })
    if blind_path:
        blind_export(results, blind_path)
    return results


def summarize(results, model_started=None):
    base = summarize_v2(results)
    base.update({
        'version': 'CEE-3/v2',
        'model_started': model_started,
        'probes': len(results),
        'not_applicable': sum(1 for item in results if item['changed_when_masked'] is None),
        'note': '结构指标 + 正向关键词初筛；Go/No-Go 仍须人工盲评。',
    })
    return base


def write_report(results, summary, out_dir):
    import json
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2),
                                      encoding='utf-8')
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                      encoding='utf-8')
    return out
