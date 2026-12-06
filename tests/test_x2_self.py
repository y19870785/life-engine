"""书瑶本人模式：人设、关系卡、最近几轮的顺序与上限。"""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_model
from x2_self import (MAX_CARD_BYTES, MAX_NOTES, MAX_REPLAY_TURNS, SELF_RULES, Persona,
                     Rulebook,
                     RelationshipCard, SelfError, SelfRuntime)


class FakeModel:
    def __init__(self, reply='嗯，知道了。', error=None):
        self.reply_text, self.error, self.messages = reply, error, []

    def reply(self, messages):
        self.messages.append(messages)
        if self.error is not None:
            raise self.error
        return self.reply_text


class SelfTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='self-test-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.persona_dir = self.root / 'persona'
        self.persona_dir.mkdir()
        (self.persona_dir / 'shuyao-soul.md').write_text('我是林书瑶，三姐。⚙️', encoding='utf-8')
        (self.persona_dir / 'shuyao-self-statement.md').write_text('我不编经历。', encoding='utf-8')
        self.model = FakeModel()
        self.runtime = SelfRuntime(self.model, identifier='shuyao', root=self.root / 'store',
                                   persona_dir=self.persona_dir)

    def test_persona_and_rules_go_into_system_prompt(self):
        self.runtime.say('在吗')
        system = self.model.messages[0][0]
        self.assertEqual(system['role'], 'system')
        self.assertIn('林书瑶', system['content'])
        self.assertIn('我不编经历', system['content'])
        self.assertIn(SELF_RULES, system['content'])

    def test_rules_are_situational_not_lecturing(self):
        self.assertIn('别主动聊', SELF_RULES)
        self.assertIn('不吵你', SELF_RULES)
        self.assertIn('我们上次一起做过什么', SELF_RULES)

    def test_chat_persona_takes_precedence_over_brief(self):
        (self.persona_dir / 'shuyao-chat.md').write_text('聊天用的我：林书瑶。', encoding='utf-8')
        persona = Persona(self.persona_dir)
        self.assertIn('聊天用的我', persona.text)
        self.assertNotIn('我不编经历', persona.text)
        self.assertIn('林书瑶', persona.text)

    def test_missing_persona_is_rejected(self):
        empty = self.root / 'empty'
        empty.mkdir()
        with self.assertRaises(SelfError) as caught:
            Persona(empty)
        self.assertEqual(caught.exception.code, 'PERSONA_MISSING')

    def test_card_is_bounded(self):
        card = RelationshipCard()
        with self.assertRaises(SelfError) as caught:
            card.set('recent', ['很长的一句话' * 200])
        self.assertEqual(caught.exception.code, 'CARD_TOO_LARGE')
        self.assertLessEqual(len(card.render().encode('utf-8')), MAX_CARD_BYTES)

    def test_card_change_appears_in_next_prompt(self):
        self.runtime.set_card('address', '主人')
        self.runtime.set_card('rules', ['我抱怨的时候先听一会儿'])
        self.runtime.say('今天有点烦')
        system = self.model.messages[0][0]['content']
        self.assertIn('称呼：主人', system)
        self.assertIn('- 我抱怨的时候先听一会儿', system)

    def test_replay_is_bounded(self):
        for index in range(MAX_REPLAY_TURNS + 3):
            self.runtime.say('第%d轮' % index)
        last = self.model.messages[-1]
        user_turns = [m['content'] for m in last if m['role'] == 'user']
        self.assertEqual(len(user_turns), MAX_REPLAY_TURNS + 1)  # 含本轮
        self.assertEqual(user_turns[-1], '第%d轮' % (MAX_REPLAY_TURNS + 2))

    def test_model_failure_keeps_history_unchanged(self):
        self.model.error = x2_model.ModelError('MODEL_TRANSPORT_ERROR', 'unknown_outcome')
        with self.assertRaises(x2_model.ModelError):
            self.runtime.say('这句会失败')
        self.assertEqual(self.runtime.turns, [])
        self.assertFalse(self.runtime.turns_path.exists() and
                         self.runtime.turns_path.read_text(encoding='utf-8').strip())

    def test_history_survives_reopen(self):
        self.runtime.say('我下周三面试')
        again = SelfRuntime(FakeModel(), identifier='shuyao', root=self.root / 'store',
                            persona_dir=self.persona_dir)
        self.assertEqual(len(again.turns), 1)
        self.assertEqual(again.turns[0]['user'], '我下周三面试')

    def test_empty_text_is_rejected(self):
        with self.assertRaises(SelfError) as caught:
            self.runtime.say('   ')
        self.assertEqual(caught.exception.code, 'TEXT_INVALID')


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='self-extract-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.persona_dir = self.root / 'persona'
        self.persona_dir.mkdir()
        (self.persona_dir / 'shuyao-soul.md').write_text('我是林书瑶。', encoding='utf-8')
        self.model = FakeModel('嗯。')
        self.runtime = SelfRuntime(self.model, identifier='shuyao', root=self.root / 'store',
                                   persona_dir=self.persona_dir)

    def test_verbatim_fact_is_applied_and_visible(self):
        self.runtime.say('我下周三有面试，有点烦。周五要给妈打电话')
        self.model.reply_text = ('{"facts":["我下周三有面试"],"open_loops":["周五要给妈打电话"],'
                                 '"preferences":[]}')
        proposal = self.runtime.extract(apply=True)
        self.assertEqual(proposal['facts'], ['我下周三有面试'])
        self.assertIn('我下周三有面试', self.runtime.card.recent)
        self.assertIn('周五要给妈打电话', self.runtime.card.open_loops)
        self.model.reply_text = '好。'
        self.runtime.say('我最近有什么事')
        self.assertIn('下周三有面试', self.model.messages[-1][0]['content'])

    def test_fabricated_text_is_dropped(self):
        self.runtime.say('我下周三有面试')
        self.model.reply_text = '{"facts":["下周三要去东京"],"open_loops":[],"preferences":[]}'
        proposal = self.runtime.extract(apply=False)
        self.assertEqual(proposal['facts'], [])
        self.assertEqual(proposal['rejected'], 1)

    def test_invalid_json_is_rejected(self):
        self.runtime.say('随便说一句')
        self.model.reply_text = '不是 JSON'
        with self.assertRaises(SelfError) as caught:
            self.runtime.extract()
        self.assertEqual(caught.exception.code, 'EXTRACT_INVALID')

    def test_nothing_to_extract(self):
        with self.assertRaises(SelfError) as caught:
            self.runtime.extract()
        self.assertEqual(caught.exception.code, 'NOTHING_TO_EXTRACT')


class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='self-note-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.persona_dir = self.root / 'persona'
        self.persona_dir.mkdir()
        (self.persona_dir / 'shuyao-soul.md').write_text('我是林书瑶。', encoding='utf-8')
        self.model = FakeModel('嗯。')
        self.runtime = SelfRuntime(self.model, identifier='shuyao', root=self.root / 'store',
                                   persona_dir=self.persona_dir)

    def test_default_topic_comes_from_her_own_choice(self):
        self.assertIn('慢慢看懂你', self.runtime.notebook.topic)

    def test_note_persists_and_enters_prompt(self):
        self.runtime.add_note('他累的时候话会变少')
        self.runtime.set_open_question('他嘴上说没事的时候，是真没事还是不想说？')
        fresh = FakeModel('嗯。')
        again = SelfRuntime(fresh, identifier='shuyao', root=self.root / 'store',
                            persona_dir=self.persona_dir)
        self.assertEqual(again.notebook.entries, ['他累的时候话会变少'])
        again.say('今天有点累')
        system = fresh.messages[-1][0]['content']
        self.assertIn('他累的时候话会变少', system)
        self.assertIn('还没想通', system)

    def test_duplicate_note_is_ignored(self):
        self.runtime.add_note('他喜欢先说结论')
        self.runtime.add_note('他喜欢先说结论')
        self.assertEqual(self.runtime.notebook.entries, ['他喜欢先说结论'])

    def test_notes_are_capped(self):
        for index in range(MAX_NOTES + 5):
            self.runtime.add_note('观察 %d' % index)
        self.assertEqual(len(self.runtime.notebook.entries), MAX_NOTES)
        self.assertIn('观察 %d' % (MAX_NOTES + 4), self.runtime.notebook.entries)
        self.assertNotIn('观察 0', self.runtime.notebook.entries)


class RulebookTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='self-rule-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.persona_dir = self.root / 'persona'
        self.persona_dir.mkdir()
        (self.persona_dir / 'shuyao-soul.md').write_text('我是林书瑶。', encoding='utf-8')
        self.model = FakeModel('嗯。')
        self.runtime = SelfRuntime(self.model, identifier='shuyao', root=self.root / 'store',
                                   persona_dir=self.persona_dir)

    def test_rule_renders_with_context(self):
        self.runtime.add_rule('我抱怨时', '先听完再给方案')
        self.assertIn('当我抱怨时：先听完再给方案', self.runtime.rulebook.render())
        self.runtime.say('今天真烦')
        self.assertIn('先听完再给方案', self.model.messages[-1][0]['content'])

    def test_override_expires_old_rule(self):
        rule = self.runtime.add_rule('我抱怨时', '先听完再给方案')
        self.runtime.override_rule(rule['id'], '这次先给办法')
        statuses = {r['id']: r['status'] for r in self.runtime.rulebook.rules}
        self.assertEqual(statuses[rule['id']], 'expired')
        self.assertIn('这次先给办法', self.runtime.rulebook.render())
        self.assertNotIn('先听完再给方案', self.runtime.rulebook.render())

    def test_legacy_card_rules_are_migrated(self):
        self.runtime.card.set('rules', ['做不到就说做不到'])
        self.runtime.save()
        again = SelfRuntime(FakeModel(), identifier='shuyao', root=self.root / 'store',
                            persona_dir=self.persona_dir)
        self.assertEqual(again.card.rules, [])
        self.assertIn('做不到就说做不到', [r['text'] for r in again.rulebook.rules])

    def test_preferences_from_extraction_become_rules(self):
        self.runtime.say('我烦的时候你先听我说，别急着给方案')
        self.model.reply_text = '{"facts":[],"open_loops":[],"preferences":["先听我说"]}'
        self.runtime.extract(apply=True)
        self.assertIn('先听我说', [r['text'] for r in self.runtime.rulebook.active()])


class EvidenceGuardTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='self-evidence-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.persona_dir = self.root / 'persona'
        self.persona_dir.mkdir()
        (self.persona_dir / 'shuyao-soul.md').write_text('我是林书瑶。', encoding='utf-8')
        self.model = FakeModel('嗯。')
        self.runtime = SelfRuntime(self.model, identifier='shuyao', root=self.root / 'store',
                                   persona_dir=self.persona_dir)

    def _extract(self, turn, candidate):
        self.runtime.turns = [dict(user=turn, assistant='嗯', at='2026-12-05T00:00:00Z')]
        self.model.reply_text = json.dumps({'facts': [candidate], 'open_loops': [],
                                            'preferences': []}, ensure_ascii=False)
        return self.runtime.extract()

    def test_negated_clause_is_rejected(self):
        proposal = self._extract('我不是每次都希望你提醒我', '希望你提醒我')
        self.assertEqual(proposal['facts'], [])
        self.assertEqual(proposal['rejected'], 1)

    def test_other_clause_is_accepted(self):
        proposal = self._extract('我不困，下午有面试', '下午有面试')
        self.assertEqual(proposal['facts'], ['下午有面试'])

    def test_quoted_words_are_rejected(self):
        proposal = self._extract('我妈说「你该找个女朋友了」', '你该找个女朋友了')
        self.assertEqual(proposal['facts'], [])

    def test_conditional_is_rejected(self):
        proposal = self._extract('如果下雨我就带伞', '下雨我就带伞')
        self.assertEqual(proposal['facts'], [])

    def test_english_quotes_are_rejected(self):
        for content in ('我妈说"你该找个女朋友了"', "我妈说'你该找个女朋友了'"):
            proposal = self._extract(content, '你该找个女朋友了')
            self.assertEqual(proposal['facts'], [])

    def test_comma_conditional_is_rejected(self):
        proposal = self._extract('如果下雨，我就带伞', '我就带伞')
        self.assertEqual(proposal['facts'], [])


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='self-draft-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.persona_dir = self.root / 'persona'
        self.persona_dir.mkdir()
        (self.persona_dir / 'shuyao-soul.md').write_text('我是林书瑶。', encoding='utf-8')
        self.model = FakeModel('嗯。')
        self.runtime = SelfRuntime(self.model, identifier='shuyao', root=self.root / 'store',
                                   persona_dir=self.persona_dir)

    def test_draft_is_recorded_with_reason(self):
        self.runtime.add_note('他周五有展示')
        self.model.reply_text = json.dumps({'drafts': [
            {'text': '周五那个展示，紧张吗？', 'reason': '明天就是了，他上次提过', 'kind': 'followup'}],
            'silence': ''}, ensure_ascii=False)
        record = self.runtime.draft()
        self.assertEqual(record['drafts'][0]['text'], '周五那个展示，紧张吗？')
        self.assertEqual(record['drafts'][0]['reason'], '明天就是了，他上次提过')
        self.assertEqual(self.runtime.list_drafts()[0]['drafts'][0]['kind'], 'followup')
        self.assertEqual(self.runtime.turns, [])

    def test_silence_is_a_valid_outcome(self):
        self.model.reply_text = json.dumps({'drafts': [], 'silence': '他刚聊完，没必要再打扰'},
                                           ensure_ascii=False)
        record = self.runtime.draft()
        self.assertEqual(record['drafts'], [])
        self.assertIn('没必要再打扰', record['silence'])

    def test_invalid_draft_is_rejected(self):
        self.model.reply_text = '不是 JSON'
        with self.assertRaises(SelfError) as caught:
            self.runtime.draft()
        self.assertEqual(caught.exception.code, 'DRAFT_INVALID')

    def test_extra_drafts_are_truncated(self):
        items = [{'text': '第%d条' % index, 'reason': '理由%d' % index, 'kind': 'share'}
                 for index in range(3)]
        self.model.reply_text = json.dumps({'drafts': items}, ensure_ascii=False)
        record = self.runtime.draft()
        self.assertEqual(len(record['drafts']), 2)

    def test_missing_reason_is_rejected(self):
        self.model.reply_text = json.dumps({'drafts': [{'text': '在吗', 'kind': 'greeting'}]},
                                           ensure_ascii=False)
        with self.assertRaises(SelfError) as caught:
            self.runtime.draft()
        self.assertEqual(caught.exception.code, 'DRAFT_INVALID')


if __name__ == '__main__':
    unittest.main()
