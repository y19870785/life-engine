"""CEE：认知演化引擎（独立模块）。

公共 API 只在本文件导出。本包不依赖 Life Engine 核心、宿主或第三方库。
"""
from .domain import (Actor, CeeError, CognitionRecord, CognitionStatus, EvolutionOp,
                     EventKind, Evidence, ExperienceEvent, OpAction, ProposalSource,
                     Reality, Scope)
from .ports import ClockPort, ModelPort
from .prompt import build_context
from .reflector import build_messages, parse_proposal, reflect, should_reflect
from .retriever import retrieve
from .store import Store, reduce_ops
from .validator import evidence_ok, validate_owner_retract, validate_proposal

__version__ = '0.1.0'

__all__ = [
    'Actor', 'CeeError', 'CognitionRecord', 'CognitionStatus', 'ClockPort', 'EventKind',
    'Evidence', 'EvolutionOp', 'ExperienceEvent', 'ModelPort', 'OpAction', 'ProposalSource',
    'Reality', 'Scope', 'Store', 'build_messages', 'evidence_ok', 'parse_proposal',
    'build_context', 'reduce_ops', 'reflect', 'retrieve', 'should_reflect',
    'validate_owner_retract', 'validate_proposal',
    '__version__',
]
