"""CEE 存储：追加、归约、重启恢复、损坏检测。"""
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from cee.domain import (Actor, CeeError, CognitionRecord, CognitionStatus, EventKind,
                        EvolutionOp, Evidence, ExperienceEvent, OpAction, ProposalSource,
                        Reality, Scope)
from cee.store import Store


def event(store, content='我写代码的时候别弹消息'):
    return ExperienceEvent(event_id=store.next_event_id(), agent_id='agent-a',
                           session_id='s1', timestamp='2026-12-05T00:00:00Z',
                           actor=Actor.USER, kind=EventKind.UTTERANCE, content=content,
                           reality=Reality.USER_CLAIMED)


def record(cognition_id='cog-1', claim='用户写代码时可能不想被打断'):
    return CognitionRecord(cognition_id=cognition_id, agent_id='agent-a',
                           scope=Scope.USER, context_tags=('写代码',), claim=claim,
                           status=CognitionStatus.TENTATIVE,
                           evidence_refs=(Evidence('evt-000001', '别弹消息'),),
                           created_at='2026-12-05T00:00:00Z')


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='cee-store-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.store = Store(self.root)

    def test_append_and_reload(self):
        self.store.append_event(event(self.store))
        self.assertEqual(len(Store(self.root).events()), 1)

    def test_create_op_reduces_to_record(self):
        item = record()
        self.store.append_op(EvolutionOp(op_seq=1, action=OpAction.CREATE, target='cog-1',
                                         source=ProposalSource.REFLECTION, record=item.to_dict()))
        state = self.store.state()
        self.assertEqual(state['cog-1'].claim, item.claim)

    def test_retract_changes_status(self):
        self.store.append_op(EvolutionOp(op_seq=1, action=OpAction.CREATE, target='cog-1',
                                         source=ProposalSource.REFLECTION, record=record().to_dict()))
        self.store.append_op(EvolutionOp(op_seq=2, action=OpAction.RETRACT, target='cog-1',
                                         source=ProposalSource.OWNER))
        self.assertEqual(self.store.state()['cog-1'].status, CognitionStatus.RETRACTED)

    def test_replay_up_to_restores_history(self):
        self.store.append_op(EvolutionOp(op_seq=1, action=OpAction.CREATE, target='cog-1',
                                         source=ProposalSource.REFLECTION, record=record().to_dict()))
        self.store.append_op(EvolutionOp(op_seq=2, action=OpAction.RETRACT, target='cog-1',
                                         source=ProposalSource.OWNER))
        self.assertEqual(self.store.state(up_to=1)['cog-1'].status, CognitionStatus.TENTATIVE)

    def test_corrupt_log_is_rejected(self):
        self.store.events_path.write_text('{not json\n', encoding='utf-8')
        with self.assertRaises(CeeError) as caught:
            self.store.events()
        self.assertEqual(caught.exception.code, 'CEE_CORRUPT')

    def test_op_before_create_is_corrupt(self):
        self.store.append_op(EvolutionOp(op_seq=1, action=OpAction.RETRACT, target='cog-1',
                                         source=ProposalSource.OWNER))
        with self.assertRaises(CeeError) as caught:
            self.store.state()
        self.assertEqual(caught.exception.code, 'CEE_CORRUPT')


if __name__ == '__main__':
    unittest.main()
