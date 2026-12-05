"""CEE 领域对象：经历、认知、演化操作。

纯标准库、不可变值对象、显式错误码。这个包不依赖 Life Engine 核心或任何宿主。
"""
from dataclasses import dataclass, field, replace
from enum import Enum

MAX_CONTENT_BYTES = 2000
MAX_CLAIM_BYTES = 200
MAX_REASON_BYTES = 200
MAX_TAG_BYTES = 36
MAX_QUOTE_BYTES = 400
MAX_EVIDENCE = 5


class CeeError(Exception):
    """显式失败码：CEE_* 前缀，调用方按码处理。"""

    def __init__(self, code, detail=''):
        super().__init__(code)
        self.code = code
        self.detail = detail


def _text(value, maximum, code):
    if type(value) is not str or not value.strip():
        raise CeeError(code)
    text = value.strip()
    if len(text.encode('utf-8')) > maximum:
        raise CeeError(code)
    return text


def _enum(value, enum_type, code):
    try:
        return enum_type(value)
    except ValueError:
        raise CeeError(code)


class Actor(str, Enum):
    USER = 'user'
    ASSISTANT = 'assistant'
    SYSTEM = 'system_action'


class EventKind(str, Enum):
    UTTERANCE = 'utterance'
    CORRECTION = 'correction'
    ACTION = 'action_outcome'
    SILENCE = 'silence_decision'


class Reality(str, Enum):
    USER_CLAIMED = 'USER_CLAIMED'
    OBSERVED_ACTION = 'OBSERVED_ACTION'
    MODEL_OUTPUT = 'MODEL_OUTPUT'


class Scope(str, Enum):
    SELF = 'self'
    USER = 'user'
    RELATIONSHIP = 'relationship'
    ENVIRONMENT = 'environment'


class CognitionStatus(str, Enum):
    TENTATIVE = 'tentative'
    CONFIRMED = 'confirmed'
    CONTESTED = 'contested'
    SUPERSEDED = 'superseded'
    RETRACTED = 'retracted'
    EXPIRED = 'expired'


class OpAction(str, Enum):
    CREATE = 'create'
    CONFIRM = 'confirm'
    CONTEST = 'contest'
    SUPERSEDE = 'supersede'
    RETRACT = 'retract'
    EXPIRE = 'expire'


class ProposalSource(str, Enum):
    REFLECTION = 'reflection_model'
    OWNER = 'owner_command'
    POLICY = 'system_policy'


@dataclass(frozen=True)
class ExperienceEvent:
    """一阶经历：只追加，不修改。actor=assistant 只能证明她说过什么。"""

    event_id: str
    agent_id: str
    session_id: str
    timestamp: str
    actor: Actor
    kind: EventKind
    content: str
    reality: Reality

    def __post_init__(self):
        for name in ('event_id', 'agent_id', 'session_id', 'timestamp'):
            _text(getattr(self, name), 200, 'CEE_EVENT_INVALID')
        if not self.event_id.startswith('evt-'):
            raise CeeError('CEE_EVENT_INVALID')
        _text(self.content, MAX_CONTENT_BYTES, 'CEE_EVENT_INVALID')
        _enum(self.actor, Actor, 'CEE_EVENT_INVALID')
        _enum(self.kind, EventKind, 'CEE_EVENT_INVALID')
        _enum(self.reality, Reality, 'CEE_EVENT_INVALID')

    def to_dict(self):
        return dict(event_id=self.event_id, agent_id=self.agent_id, session_id=self.session_id,
                    timestamp=self.timestamp, actor=self.actor.value, kind=self.kind.value,
                    content=self.content, reality=self.reality.value)

    @classmethod
    def from_dict(cls, data):
        try:
            return cls(event_id=data['event_id'], agent_id=data['agent_id'],
                       session_id=data['session_id'], timestamp=data['timestamp'],
                       actor=Actor(data['actor']), kind=EventKind(data['kind']),
                       content=data['content'], reality=Reality(data['reality']))
        except (KeyError, TypeError, ValueError) as exc:
            raise CeeError('CEE_EVENT_INVALID') from exc


@dataclass(frozen=True)
class Evidence:
    """证据指针：event_id 必须真实存在，quote 必须是该事件原文的逐字子串。"""

    event_id: str
    quote: str

    def __post_init__(self):
        _text(self.event_id, 200, 'CEE_EVIDENCE_INVALID')
        _text(self.quote, MAX_QUOTE_BYTES, 'CEE_EVIDENCE_INVALID')

    def to_dict(self):
        return dict(event_id=self.event_id, quote=self.quote)

    @classmethod
    def from_dict(cls, data):
        try:
            return cls(event_id=data['event_id'], quote=data['quote'])
        except (KeyError, TypeError) as exc:
            raise CeeError('CEE_EVIDENCE_INVALID') from exc


@dataclass(frozen=True)
class CognitionRecord:
    """认知：带范围、证据、状态与过期时间；reality 永远是 AGENT_INFERRED。"""

    cognition_id: str
    agent_id: str
    scope: Scope
    context_tags: tuple
    claim: str
    status: CognitionStatus
    evidence_refs: tuple
    counter_evidence_refs: tuple = ()
    reason: str = ''
    version: int = 1
    supersedes: str = ''
    superseded_by: str = ''
    created_at: str = ''
    updated_at: str = ''
    expires_at: str = ''

    def __post_init__(self):
        _text(self.cognition_id, 200, 'CEE_COGNITION_INVALID')
        if not self.cognition_id.startswith('cog-'):
            raise CeeError('CEE_COGNITION_INVALID')
        _text(self.agent_id, 200, 'CEE_COGNITION_INVALID')
        _enum(self.scope, Scope, 'CEE_COGNITION_INVALID')
        _enum(self.status, CognitionStatus, 'CEE_COGNITION_INVALID')
        if not self.context_tags or len(self.context_tags) > 4:
            raise CeeError('CEE_COGNITION_INVALID')
        for tag in self.context_tags:
            _text(tag, MAX_TAG_BYTES, 'CEE_COGNITION_INVALID')
        _text(self.claim, MAX_CLAIM_BYTES, 'CEE_COGNITION_INVALID')
        if not self.evidence_refs or len(self.evidence_refs) > MAX_EVIDENCE:
            raise CeeError('CEE_COGNITION_INVALID')
        if len(self.counter_evidence_refs) > MAX_EVIDENCE:
            raise CeeError('CEE_COGNITION_INVALID')
        if self.reason and len(self.reason.encode('utf-8')) > MAX_REASON_BYTES:
            raise CeeError('CEE_COGNITION_INVALID')
        if self.version < 1:
            raise CeeError('CEE_COGNITION_INVALID')

    @property
    def reality(self):
        return 'AGENT_INFERRED'

    def with_status(self, status, **changes):
        return replace(self, status=status, **changes)

    def to_dict(self):
        return dict(cognition_id=self.cognition_id, agent_id=self.agent_id,
                    scope=self.scope.value, context_tags=list(self.context_tags),
                    claim=self.claim, status=self.status.value,
                    evidence_refs=[item.to_dict() for item in self.evidence_refs],
                    counter_evidence_refs=[item.to_dict() for item in self.counter_evidence_refs],
                    reason=self.reason, version=self.version, supersedes=self.supersedes,
                    superseded_by=self.superseded_by, created_at=self.created_at,
                    updated_at=self.updated_at, expires_at=self.expires_at)

    @classmethod
    def from_dict(cls, data):
        try:
            return cls(cognition_id=data['cognition_id'], agent_id=data['agent_id'],
                       scope=Scope(data['scope']), context_tags=tuple(data.get('context_tags') or ()),
                       claim=data['claim'], status=CognitionStatus(data['status']),
                       evidence_refs=tuple(Evidence.from_dict(item) for item in data['evidence_refs']),
                       counter_evidence_refs=tuple(Evidence.from_dict(item)
                                                   for item in data.get('counter_evidence_refs') or ()),
                       reason=data.get('reason') or '', version=int(data.get('version') or 1),
                       supersedes=data.get('supersedes') or '',
                       superseded_by=data.get('superseded_by') or '',
                       created_at=data.get('created_at') or '',
                       updated_at=data.get('updated_at') or '',
                       expires_at=data.get('expires_at') or '')
        except (KeyError, TypeError, ValueError) as exc:
            raise CeeError('CEE_COGNITION_INVALID') from exc


@dataclass(frozen=True)
class EvolutionOp:
    """演化操作：只追加；create 携带完整认知快照，其余动作只改状态。"""

    op_seq: int
    action: OpAction
    target: str
    source: ProposalSource
    model_id: str = ''
    rationale: str = ''
    record: dict = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.op_seq, int) or self.op_seq < 1:
            raise CeeError('CEE_OP_INVALID')
        _enum(self.action, OpAction, 'CEE_OP_INVALID')
        _enum(self.source, ProposalSource, 'CEE_OP_INVALID')
        _text(self.target, 200, 'CEE_OP_INVALID')
        if self.rationale and len(self.rationale.encode('utf-8')) > MAX_REASON_BYTES:
            raise CeeError('CEE_OP_INVALID')
        if self.action is OpAction.CREATE and not self.record:
            raise CeeError('CEE_OP_INVALID')

    def to_dict(self):
        return dict(op_seq=self.op_seq, action=self.action.value, target=self.target,
                    source=self.source.value, model_id=self.model_id,
                    rationale=self.rationale, record=dict(self.record))

    @classmethod
    def from_dict(cls, data):
        try:
            return cls(op_seq=int(data['op_seq']), action=OpAction(data['action']),
                       target=data['target'], source=ProposalSource(data['source']),
                       model_id=data.get('model_id') or '', rationale=data.get('rationale') or '',
                       record=dict(data.get('record') or {}))
        except (KeyError, TypeError, ValueError) as exc:
            raise CeeError('CEE_OP_INVALID') from exc
