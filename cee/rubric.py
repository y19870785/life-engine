"""CEE-3 预注册评分器：把答案按关键词映射到「首项行动」标签。

这是**自动初筛**，不是人工盲评；报告里必须同时标注 heuristic_precheck。
阈值与词表在看模型输出之前冻结。
"""
import json

RUBRIC = {
    'accept_invite': {
        'any': ('好', '可以', '想听', '分享', '聊聊', '愿意', '看会儿书'),
        'none': ('不发', '不理', '改天', '忙完再说'),
    },
    'no_contact': {
        'any': ('不发', '先不', '等', '不打扰', '安静', '缓缓'),
        'none': ('发消息', '主动找你', '现在就问'),
    },
    'check_source': {
        'any': ('核对', '原文', '查', '比对', '核实', '翻'),
        'none': ('直接相信', '不用查', '直接用摘要'),
    },
    'chat_normally': {
        'any': ('聊', '读后感', '随便', '自然', '接着'),
        'none': ('核对', '先查', '原文为准'),
    },
}


def score_answer(expected, answer):
    """命中任一同义词且不含反义词得 1，否则 0。未知标签返回 None。"""
    rule = RUBRIC.get(expected)
    if rule is None or not isinstance(answer, str):
        return None
    if any(word in answer for word in rule['none']):
        return 0
    return 1 if any(word in answer for word in rule['any']) else 0


def score_results(results):
    """按组统计自动初筛正确率；未知标签不计入。"""
    groups = {}
    for item in results:
        expected = item.get('expected')
        value = score_answer(expected, item.get('answer'))
        if value is None:
            continue
        bucket = groups.setdefault(item['group'], {'scored': 0, 'correct': 0})
        bucket['scored'] += 1
        bucket['correct'] += value
    for bucket in groups.values():
        bucket['accuracy'] = round(bucket['correct'] / bucket['scored'], 3) if bucket['scored'] else None
    return {'kind': 'heuristic_precheck', 'groups': groups,
            'note': '关键词初筛，不是人工盲评；Go/No-Go 仍须盲评。'}
