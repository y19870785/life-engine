"""CEE 情境检索：纯标准库，按范围/标签/词面排序，带字节预算；宁可不注入。

不引入向量库；相关性不足时返回空集，避免无关认知引发过度泛化。
过期（expires_at <= now）的认知不进入检索。
"""
import re
from datetime import datetime, timezone

from .domain import CognitionStatus, Scope

ACTIVE_STATUSES = (CognitionStatus.TENTATIVE, CognitionStatus.CONFIRMED, CognitionStatus.CONTESTED)
STATUS_WEIGHT = {CognitionStatus.CONFIRMED: 1.0, CognitionStatus.TENTATIVE: 0.8,
                 CognitionStatus.CONTESTED: 0.5}
MIN_SCORE = 0.15
CJK = re.compile(r'[\u4e00-\u9fff]')
LATIN = re.compile(r'[a-zA-Z0-9_]+')


def _now_iso():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _tokens(text):
    text = (text or '').lower()
    tokens = set(LATIN.findall(text))
    cjk = ''.join(CJK.findall(text))
    tokens.update(cjk[i:i + 2] for i in range(len(cjk) - 1))
    if len(cjk) == 1:
        tokens.add(cjk)
    return tokens


def score(record, query_text, query_tokens, scope):
    if scope is not None and record.scope is not scope:
        return 0.0
    tag_tokens = set()
    for tag in record.context_tags:
        tag_tokens.update(_tokens(tag))
    claim_tokens = _tokens(record.claim)
    tag_hit = len(query_tokens & tag_tokens) / max(1, len(tag_tokens))
    claim_hit = len(query_tokens & claim_tokens) / max(1, len(claim_tokens))
    # 中文短标签整词出现在查询里，给一次强命中（「忙」应匹配「很忙」）。
    whole = 1.0 if any(tag and tag in query_text for tag in record.context_tags) else 0.0
    relevance = max(whole, 0.7 * tag_hit + 0.3 * claim_hit)
    return STATUS_WEIGHT.get(record.status, 0.0) * relevance


def retrieve(records, query, scope=None, k=5, budget_bytes=1200, now=None):
    """返回 [(record, score)]，按分数降序，受条数与字节预算约束。"""
    now = now or _now_iso()
    query_tokens = _tokens(query)
    ranked = []
    for record in records:
        if record.status not in ACTIVE_STATUSES:
            continue
        if record.expires_at and record.expires_at <= now:
            continue
        value = score(record, query, query_tokens, scope)
        if value >= MIN_SCORE:
            ranked.append((record, value))
    ranked.sort(key=lambda item: (-item[1], item[0].cognition_id))
    selected, used = [], 0
    for record, value in ranked[:max(0, k)]:
        size = len(_render(record).encode('utf-8'))
        if used + size > budget_bytes:
            continue
        selected.append((record, value))
        used += size
    return selected


def _render(record):
    label = '已确认' if record.status is CognitionStatus.CONFIRMED else (
        '暂定' if record.status is CognitionStatus.TENTATIVE else '存在分歧')
    tags = '、'.join(record.context_tags)
    return '[%s][%s] %s' % (label, tags, record.claim)
