"""CEE-2：反思闭环与情境注入。"""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from cee import CeeError, CognitionStatus, Evidence, Scope, Store, build_context, reflect
from cee.domain import Actor, CognitionRecord, EventKind, ExperienceEvent, OpAction, Reality


class FakeModel:
    name = 'fake'

    def __init__(self, text):
        self.text = text
        self.calls = []

    def complete(self, messages):
        self.calls.append(messages)
        return self.text


def add_event(store, content='我写代码的时候别弹消息', kind=EventKind.UTTERANCE):
    event = ExperienceEvent(event_id=store.next_event_id(), agent_id='agent-a',
                            session_id='s1', timestamp='2026-12-06T00:00:00Z',
                            actor=Actor.USER, kind=kind, content=content,
                            reality=Reality.USER_CLAIMED)
    store.append_event(event)
    return event


def proposal(event_id='evt-000001', quote='别弹消息'):
    return json.dumps({'action': 'create', 'scope': 'user',
                       'context_tags': ['写代码'], 'claim': '用户写代码时可能不想被打断',
                       'evidence': [{'event_id': event_id, 'quote': quote}],
                       'reason': '明确说过', 'requested_status': 'tentative'},
                      ensure_ascii=False)


class ReflectTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='cee-reflect-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.store = Store(self.root)

    def test_gate_skips_without_calling_model(self):
        add_event(self.store)
        model = FakeModel(proposal())
        result = reflect(self.store, 'agent-a', model, self.store.events())
        self.assertEqual(result['action'], 'skipped')
        self.assertEqual(model.calls, [])

    def test_explicit_reflect_creates_cognition(self):
        add_event(self.store)
        model = FakeModel(proposal())
        result = reflect(self.store, 'agent-a', model, self.store.events(), explicit=True)
        self.assertEqual(result['action'], 'create')
        state = self.store.state()
        self.assertEqual(state[result['cognition_id']].status, CognitionStatus.TENTATIVE)
        self.assertEqual(len(model.calls), 1)

    def test_invalid_json_is_dropped(self):
        add_event(self.store)
        model = FakeModel('不是 JSON')
        with self.assertRaises(CeeError) as caught:
            reflect(self.store, 'agent-a', model, self.store.events(), explicit=True)
        self.assertEqual(caught.exception.code, 'CEE_PROPOSAL_INVALID')
        self.assertEqual(self.store.ops(), [])

    def test_negated_evidence_is_rejected(self):
        add_event(self.store, content='我不是每次都希望你提醒我')
        model = FakeModel(proposal(quote='希望你提醒我'))
        with self.assertRaises(CeeError) as caught:
            reflect(self.store, 'agent-a', model, self.store.events(), explicit=True)
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_QUOTE')
        self.assertEqual(self.store.ops(), [])

    def test_correction_word_triggers_gate(self):
        add_event(self.store, content='不是的，我只是那天忙')
        model = FakeModel(proposal(quote='我只是那天忙'))
        result = reflect(self.store, 'agent-a', model, self.store.events())
        self.assertEqual(result['action'], 'create')

    def test_supersede_retires_old_cognition(self):
        add_event(self.store)
        first = reflect(self.store, 'agent-a', FakeModel(proposal()), self.store.events(),
                        explicit=True)
        replacement = json.dumps({
            'action': 'create', 'scope': 'user', 'context_tags': ['写代码'],
            'claim': '用户写代码时可以短聊', 'evidence': [
                {'event_id': 'evt-000001', 'quote': '别弹消息'}],
            'reason': '改口', 'requested_status': 'tentative',
            'supersedes': first['cognition_id']}, ensure_ascii=False)
        second = reflect(self.store, 'agent-a', FakeModel(replacement), self.store.events(),
                         explicit=True)
        self.assertEqual(second['action'], 'supersede')
        state = self.store.state()
        self.assertEqual(state[first['cognition_id']].status, CognitionStatus.SUPERSEDED)
        self.assertEqual(state[second['cognition_id']].supersedes, first['cognition_id'])
        self.assertEqual([op.action.value for op in self.store.ops()], ['create', 'supersede'])

    def test_injection_excludes_retracted_and_labels_tentative(self):
        add_event(self.store)
        model = FakeModel(proposal())
        result = reflect(self.store, 'agent-a', model, self.store.events(), explicit=True)
        state = self.store.state()
        text = build_context(state.values(), '我在写代码')
        self.assertIn('暂定', text)
        self.assertIn('用户写代码时可能不想被打断', text)
        from cee.domain import EvolutionOp, ProposalSource
        self.store.append_op(EvolutionOp(op_seq=self.store.next_op_seq(), action=OpAction.RETRACT,
                                         target=result['cognition_id'],
                                         source=ProposalSource.OWNER))
        self.assertEqual(build_context(self.store.state().values(), '我在写代码'), '')


if __name__ == '__main__':
    unittest.main()
