"""CEE 校验 V1–V10：负例优先。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from cee.domain import (Actor, CeeError, CognitionRecord, CognitionStatus, EventKind,
                        Evidence, ExperienceEvent, Reality, Scope)
from cee.validator import validate_proposal


def event(event_id='evt-000001', content='我写代码的时候别弹消息', actor=Actor.USER,
          agent='agent-a'):
    return ExperienceEvent(event_id=event_id, agent_id=agent, session_id='s1',
                           timestamp='2026-12-05T00:00:00Z', actor=actor,
                           kind=EventKind.UTTERANCE, content=content,
                           reality=Reality.USER_CLAIMED)


def proposal(**overrides):
    base = dict(action='create', scope='user', context_tags=['写代码'],
                claim='用户写代码时可能不想被打断',
                evidence=[{'event_id': 'evt-000001', 'quote': '别弹消息'}],
                reason='明确说过', requested_status='tentative')
    base.update(overrides)
    return base


class ValidatorTests(unittest.TestCase):
    def test_valid_create(self):
        action, payload = validate_proposal(proposal(), [event()], {}, 'agent-a',
                                            now='2026-12-05T00:00:00Z')
        self.assertEqual(action, 'create')
        self.assertEqual(payload['record'].status, CognitionStatus.TENTATIVE)

    def test_noop_is_allowed(self):
        action, payload = validate_proposal({'action': 'noop', 'noop_reason': '证据不足'},
                                            [event()], {}, 'agent-a')
        self.assertEqual(action, 'noop')

    def test_negated_quote_is_rejected(self):
        item = event(content='我不是每次都希望你提醒我')
        bad = proposal(evidence=[{'event_id': 'evt-000001', 'quote': '希望你提醒我'}])
        with self.assertRaises(CeeError) as caught:
            validate_proposal(bad, [item], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_QUOTE')

    def test_quoted_words_are_rejected(self):
        item = event(content='我妈说「你该找个女朋友了」')
        bad = proposal(evidence=[{'event_id': 'evt-000001', 'quote': '你该找个女朋友了'}])
        with self.assertRaises(CeeError) as caught:
            validate_proposal(bad, [item], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_QUOTE')

    def test_english_quotes_are_rejected(self):
        for content in ('我妈说"你该找个女朋友了"', "我妈说'你该找个女朋友了'"):
            item = event(content=content)
            bad = proposal(evidence=[{'event_id': 'evt-000001', 'quote': '你该找个女朋友了'}])
            with self.assertRaises(CeeError) as caught:
                validate_proposal(bad, [item], {}, 'agent-a')
            self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_QUOTE')

    def test_comma_conditional_is_rejected(self):
        item = event(content='如果下雨，我就带伞')
        bad = proposal(context_tags=['天气'], claim='用户会带伞',
                       evidence=[{'event_id': 'evt-000001', 'quote': '我就带伞'}])
        with self.assertRaises(CeeError) as caught:
            validate_proposal(bad, [item], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_QUOTE')

    def test_non_inferred_reality_is_rejected(self):
        bad = proposal()
        bad['reality_status'] = 'USER_CLAIMED'
        with self.assertRaises(CeeError) as caught:
            validate_proposal(bad, [event()], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_REALITY_DENIED')

    def test_assistant_only_evidence_is_rejected(self):
        item = event(actor=Actor.ASSISTANT)
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(), [item], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_ASSISTANT_ONLY')

    def test_unknown_event_is_rejected(self):
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(), [], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_UNKNOWN')

    def test_cross_agent_event_is_rejected(self):
        item = event(agent='agent-b')
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(), [item], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_EVIDENCE_CROSS_AGENT')

    def test_confirmed_request_is_downgraded(self):
        action, payload = validate_proposal(proposal(requested_status='confirmed'),
                                            [event()], {}, 'agent-a')
        self.assertEqual(payload['record'].status, CognitionStatus.TENTATIVE)

    def test_exact_duplicate_is_rejected(self):
        existing = CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                                   context_tags=('写代码',), claim='用户写代码时可能不想被打断',
                                   status=CognitionStatus.TENTATIVE,
                                   evidence_refs=(Evidence('evt-000001', '别弹消息'),))
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(), [event()], {'cog-1': existing}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_DUPLICATE')

    def test_daily_limit_is_enforced(self):
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(), [event()], {}, 'agent-a', today_creates=3)
        self.assertEqual(caught.exception.code, 'CEE_DAILY_LIMIT')

    def test_supersede_must_point_to_active_record(self):
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(supersedes='cog-9'), [event()], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_SUPERSEDE_UNKNOWN')

    def test_tags_are_required(self):
        with self.assertRaises(CeeError) as caught:
            validate_proposal(proposal(context_tags=[]), [event()], {}, 'agent-a')
        self.assertEqual(caught.exception.code, 'CEE_TAGS_INVALID')

    def test_confirm_needs_two_distinct_events(self):
        from cee.validator import validate_transition
        from cee.domain import OpAction
        one = CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                              context_tags=('工作',), claim='x',
                              status=CognitionStatus.TENTATIVE,
                              evidence_refs=(Evidence('evt-000001', '别弹消息'),))
        with self.assertRaises(CeeError) as caught:
            validate_transition({'cog-1': one}, 'cog-1', 'confirm')
        self.assertEqual(caught.exception.code, 'CEE_CONFIRM_NEEDS_TWO_EVENTS')
        two = one.__class__(**{**one.__dict__,
                               'evidence_refs': (Evidence('evt-000001', '别弹消息'),
                                                 Evidence('evt-000002', '别弹消息'))})
        record, action = validate_transition({'cog-1': two}, 'cog-1', 'confirm')
        self.assertIs(action, OpAction.CONFIRM)

    def test_transition_state_guard(self):
        from cee.validator import validate_transition
        retracted = CognitionRecord(cognition_id='cog-1', agent_id='agent-a', scope=Scope.USER,
                                    context_tags=('工作',), claim='x',
                                    status=CognitionStatus.RETRACTED,
                                    evidence_refs=(Evidence('evt-000001', '别弹消息'),))
        with self.assertRaises(CeeError):
            validate_transition({'cog-1': retracted}, 'cog-1', 'contest')


if __name__ == '__main__':
    unittest.main()
