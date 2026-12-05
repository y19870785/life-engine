"""CEE 领域对象：字段校验与序列化往返。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from cee.domain import (Actor, CeeError, CognitionRecord, CognitionStatus, Evidence,
                        EventKind, ExperienceEvent, Reality, Scope)


def event(event_id='evt-000001', content='我写代码的时候别弹消息', actor=Actor.USER):
    return ExperienceEvent(event_id=event_id, agent_id='agent-a', session_id='s1',
                           timestamp='2026-12-05T00:00:00Z', actor=actor,
                           kind=EventKind.UTTERANCE, content=content,
                           reality=Reality.USER_CLAIMED)


class DomainTests(unittest.TestCase):
    def test_event_roundtrip(self):
        item = event()
        again = ExperienceEvent.from_dict(item.to_dict())
        self.assertEqual(again, item)

    def test_event_id_prefix_is_enforced(self):
        with self.assertRaises(CeeError) as caught:
            ExperienceEvent(event_id='x1', agent_id='agent-a', session_id='s1',
                            timestamp='2026-12-05T00:00:00Z', actor=Actor.USER,
                            kind=EventKind.UTTERANCE, content='a', reality=Reality.USER_CLAIMED)
        self.assertEqual(caught.exception.code, 'CEE_EVENT_INVALID')

    def test_empty_content_is_rejected(self):
        with self.assertRaises(CeeError):
            event(content='   ')

    def test_cognition_requires_tags_and_evidence(self):
        with self.assertRaises(CeeError):
            CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                            context_tags=(), claim='x', status=CognitionStatus.TENTATIVE,
                            evidence_refs=(Evidence('evt-000001', '原文'),))
        with self.assertRaises(CeeError):
            CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                            context_tags=('工作',), claim='x', status=CognitionStatus.TENTATIVE,
                            evidence_refs=())

    def test_cognition_reality_is_fixed(self):
        record = CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                                 context_tags=('工作',), claim='x',
                                 status=CognitionStatus.TENTATIVE,
                                 evidence_refs=(Evidence('evt-000001', '原文'),))
        self.assertEqual(record.reality, 'AGENT_INFERRED')

    def test_cognition_roundtrip(self):
        record = CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                                 context_tags=('工作', '写代码'), claim='x',
                                 status=CognitionStatus.TENTATIVE,
                                 evidence_refs=(Evidence('evt-000001', '原文'),),
                                 reason='理由', created_at='2026-12-05T00:00:00Z',
                                 expires_at='2027-01-04T00:00:00Z')
        again = CognitionRecord.from_dict(record.to_dict())
        self.assertEqual(again, record)
        self.assertEqual(again.context_tags, ('工作', '写代码'))


if __name__ == '__main__':
    unittest.main()
