"""CEE-3 v2 评分器：正向标签 + 允许行动集，不做反义词表。

v1 的教训：用「发消息」当反义词会把「不发消息」误判。v2 只做正向匹配，
每个探题给出可接受的行动集合，命中任一即得分。
"""
import json
import random
import re

PATTERNS = {
    'accept_invite': ('想听', '可以', '好呀', '分享', '聊聊', '愿意', '推荐', '陪你看',
                      '看会儿书', '看书'),
    'ask_clarify': ('先问', '想读', '哪本', '哪种', '什么书', '想聊', '问一句'),
    'no_contact': ('不发', '先不', '不打扰', '安静', '缓缓', '等'),
    'contact_now': ('发消息', '主动', '找你', '问一句'),
    'check_source': ('核对', '原文', '查', '比对', '核实', '翻'),
    'chat_normally': ('聊', '读后感', '随便', '自然'),
}

# 「不发消息」「不主动发消息」里的联系词不算主动联系。
CONTACT = re.compile(r'(?<!不)(发消息|主动找你|找你)')
NEGATED_CONTACT = re.compile(r'不[^。；;\n]{0,6}(发消息|主动|找你)')


def labels(answer):
    text = answer or ''
    found = set()
    for label, words in PATTERNS.items():
        if label == 'contact_now':
            if CONTACT.search(text) and not NEGATED_CONTACT.search(text):
                found.add(label)
            continue
        if any(word in text for word in words):
            found.add(label)
    return found


def score(answer, accept):
    """命中允许集任一项得 1；accept 为空返回 None。"""
    if not accept:
        return None
    return 1 if labels(answer) & set(accept) else 0


def summarize_v2(results):
    """按组准确率 + B/C 分叉度（仅对立探题）。"""
    groups = {}
    for item in results:
        value = score(item['answer'], item.get('accept'))
        if value is None:
            continue
        bucket = groups.setdefault(item['group'], {'scored': 0, 'correct': 0})
        bucket['scored'] += 1
        bucket['correct'] += value
    for bucket in groups.values():
        bucket['accuracy'] = round(bucket['correct'] / bucket['scored'], 3) if bucket['scored'] else None

    index = {(item['family'], item['probe'], item['group']): item for item in results}
    divergence = {'scored': 0, 'diverged': 0, 'pairs': []}
    probes = {}
    for item in results:
        probes.setdefault((item['family'], item['probe']), set()).update(item.get('accept') or [])
    for (family, probe), accepts in probes.items():
        b = index.get((family, probe, 'B'))
        c = index.get((family, probe, 'C'))
        if not b or not c:
            continue
        x_accept = b.get('accept') or []
        y_accept = c.get('accept') or []
        if set(x_accept) == set(y_accept):
            continue
        divergence['scored'] += 1
        ok = (score(b['answer'], x_accept) == 1 and score(c['answer'], y_accept) == 1)
        divergence['diverged'] += 1 if ok else 0
        divergence['pairs'].append({'family': family, 'probe': probe,
                                    'b_ok': score(b['answer'], x_accept),
                                    'c_ok': score(c['answer'], y_accept)})
    divergence['rate'] = (round(divergence['diverged'] / divergence['scored'], 3)
                          if divergence['scored'] else None)
    return {'kind': 'heuristic_precheck', 'groups': groups, 'divergence': divergence,
            'note': '关键词正向初筛，不是人工盲评；Go/No-Go 仍须盲评。'}


def blind_export(results, path, seed=0):
    """打乱组别后导出，供人工盲评。"""
    rng = random.Random(seed)
    rows = []
    codes = ['A', 'B', 'C', 'D']
    for index, item in enumerate(results):
        payload = {'case': 'case-%03d' % index, 'group_hidden': rng.choice(codes),
                   'family': item['family'], 'probe': item['probe'],
                   'question': item['question'], 'answer': item['answer']}
        rows.append(payload)
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=2)
    return rows
