"""CEE 提示拼装：把检索到的认知渲染成一段可注入文本。

证据段与认知段分开；撤回/过期/被替代的认知永远不出现；无相关内容返回空串。
"""
from .domain import CognitionStatus
from .retriever import retrieve

LABELS = {
    CognitionStatus.CONFIRMED: '已确认',
    CognitionStatus.TENTATIVE: '暂定',
    CognitionStatus.CONTESTED: '存在分歧',
}

HEADER = '【她目前的认知（按情境使用，不要念出来）】'


def build_context(records, query, scope=None, k=5, budget_bytes=1200, now=None):
    """返回注入文本；没有匹配或超预算时返回空串。"""
    selected = retrieve(records, query, scope=scope, k=k, budget_bytes=budget_bytes, now=now)
    if not selected:
        return ''
    lines = [HEADER]
    for record, _ in selected:
        label = LABELS.get(record.status, '暂定')
        tags = '、'.join(record.context_tags)
        lines.append('- [%s][%s] %s' % (label, tags, record.claim))
    return '\n'.join(lines)
