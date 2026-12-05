"""CEE 写入校验 V1–V10：模型只提建议，程序决定是否落盘。

证据规则与 SY-2 的修复一致：候选必须落在完整分句里，且分句在候选之前不能有否定，
候选不能在引号内，条件句的结论不采信。
"""
import re

from .domain import (CeeError, CognitionRecord, CognitionStatus, Evidence, OpAction,
                     ProposalSource, Scope, MAX_EVIDENCE)

MAX_DAILY_CREATES = 3
NEGATION_WORDS = ('不', '没', '别', '勿', '未', '无需', '不用', '不必', '不能', '不会', '不要', '并不')
CONDITIONAL_PREFIXES = ('如果', '要是', '假如', '万一', '倘若')
CLAUSE_SPLIT = re.compile(r'[，,。！？；;!?\n]+')
QUOTE_PAIRS = ('「」', '『』', '“”', '"' + '"', "'" + "'")
ASSISTANT_ONLY = 'CEE_EVIDENCE_ASSISTANT_ONLY'


def clause_allows(clause, text):
    start = clause.find(text)
    if start < 0:
        return False
    if any(word in clause[:start] for word in NEGATION_WORDS):
        return False
    for left, right in QUOTE_PAIRS:
        opened, closed = clause.find(left), clause.find(right)
        if 0 <= opened < start and start + len(text) <= (closed if closed > opened else -1):
            return False
    stripped = clause.strip()
    if stripped.startswith(CONDITIONAL_PREFIXES) and any(word in clause for word in ('就', '那', '才')):
        return False
    return True


def evidence_ok(quote, content):
    for clause in CLAUSE_SPLIT.split(content):
        if quote in clause and clause_allows(clause, quote):
            return True
    return False


def _bounded(value, maximum, code):
    if type(value) is not str or not value.strip():
        raise CeeError(code)
    text = value.strip()
    if len(text.encode('utf-8')) > maximum:
        raise CeeError(code)
    return text


def _parse_scope(proposal):
    try:
        return Scope(proposal.get('scope'))
    except ValueError as exc:
        raise CeeError('CEE_SCOPE_INVALID') from exc


def _validate_evidence(proposal, events_by_id, agent_id):
    items = proposal.get('evidence')
    if not isinstance(items, list) or not items or len(items) > MAX_EVIDENCE:
        raise CeeError('CEE_EVIDENCE_INVALID')
    evidence, actors = [], set()
    for item in items:
        if not isinstance(item, dict):
            raise CeeError('CEE_EVIDENCE_INVALID')
        try:
            pointer = Evidence.from_dict(item)
        except CeeError as exc:
            raise CeeError('CEE_EVIDENCE_INVALID') from exc
        event = events_by_id.get(pointer.event_id)
        if event is None:
            raise CeeError('CEE_EVIDENCE_UNKNOWN')          # V2
        if event.agent_id != agent_id:
            raise CeeError('CEE_EVIDENCE_CROSS_AGENT')      # V2
        if not evidence_ok(pointer.quote, event.content):
            raise CeeError('CEE_EVIDENCE_QUOTE')            # V3+V4
        actors.add(event.actor.value)
        evidence.append(pointer)
    if actors == {'assistant'}:
        raise CeeError(ASSISTANT_ONLY)                      # V6
    return tuple(evidence)


def validate_proposal(proposal, events, records, agent_id, today_creates=0,
                      now='', model_id=''):
    """返回 (action, payload)。noop 是合法结果。"""
    if not isinstance(proposal, dict):
        raise CeeError('CEE_PROPOSAL_INVALID')
    if proposal.get('action') == 'noop':
        reason = str(proposal.get('noop_reason') or '').strip()
        return 'noop', {'noop_reason': reason[:200]}
    if proposal.get('action') != 'create':
        raise CeeError('CEE_PROPOSAL_INVALID')

    scope = _parse_scope(proposal)
    tags = proposal.get('context_tags')
    if not isinstance(tags, list) or not 1 <= len(tags) <= 4:
        raise CeeError('CEE_TAGS_INVALID')                  # V1
    tags = tuple(_bounded(tag, 36, 'CEE_TAGS_INVALID') for tag in tags)
    claim = _bounded(proposal.get('claim'), 200, 'CEE_CLAIM_INVALID')        # V1
    reason = _bounded(proposal.get('reason'), 200, 'CEE_REASON_INVALID')     # V1

    events_by_id = {event.event_id: event for event in events}
    evidence = _validate_evidence(proposal, events_by_id, agent_id)          # V2–V6

    requested = proposal.get('requested_status') or 'tentative'
    status = CognitionStatus.CONFIRMED if requested == 'confirmed' else CognitionStatus.TENTATIVE
    if status is CognitionStatus.CONFIRMED:                                  # V8
        status = CognitionStatus.TENTATIVE

    supersedes = str(proposal.get('supersedes') or '').strip()
    active = {key: record for key, record in records.items()
              if record.status in (CognitionStatus.TENTATIVE, CognitionStatus.CONFIRMED,
                                   CognitionStatus.CONTESTED)}
    if supersedes:
        target = records.get(supersedes)
        if target is None or target.agent_id != agent_id:
            raise CeeError('CEE_SUPERSEDE_UNKNOWN')
        if supersedes not in active:
            raise CeeError('CEE_SUPERSEDE_INACTIVE')
    elif any(record.scope is scope and record.claim == claim for record in active.values()):
        raise CeeError('CEE_DUPLICATE')                                      # V9（精确重复）

    if today_creates >= MAX_DAILY_CREATES:
        raise CeeError('CEE_DAILY_LIMIT')                                    # V10

    used = []
    for key in records:
        if key.startswith('cog-'):
            try:
                used.append(int(key.split('-', 1)[1]))
            except ValueError:
                continue
    cognition_id = 'cog-%06d' % (max(used, default=0) + 1)
    record = CognitionRecord(
        cognition_id=cognition_id, agent_id=agent_id, scope=scope, context_tags=tags,
        claim=claim, status=status, evidence_refs=evidence, reason=reason,
        supersedes=supersedes, created_at=now, updated_at=now,
        expires_at=str(proposal.get('expires_at') or '').strip())
    payload = dict(record=record, model_id=model_id,
                   rationale=reason, source=ProposalSource.REFLECTION)
    return 'create', payload


def validate_owner_retract(records, cognition_id):
    record = records.get(cognition_id)
    if record is None:
        raise CeeError('CEE_NOT_FOUND')
    return record
