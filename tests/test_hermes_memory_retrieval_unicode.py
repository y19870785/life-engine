"""普通事件词面特征的Unicode类别边界，不改编号或角色标签路径。"""
from datetime import datetime, timezone
from pathlib import Path
import sys
from types import SimpleNamespace
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'integrations/hermes_memory'))
import recall_service as selection  # noqa: E402

RANGES = ((0x3400, 0x9fff), (0x20000, 0x323af), (0x3040, 0x30ff),
          (0xac00, 0xd7af), (0xf900, 0xfaff))


class RetrievalUnicodeTests(unittest.TestCase):
    def record(self, key, bullet):
        return SimpleNamespace(memory_id=key, created_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
                               subjects=(), content='\n'.join((
                                   '[角色扮演回忆]', '期间记得的事：', '- ' + bullet,
                                   '这是一次角色扮演经历，不是真实发生过的事实。')))

    def keys(self, query, *bullets):
        records = [self.record(str(index), bullet) for index, bullet in enumerate(bullets)]
        normalized = selection.validate_query(query, 6, 6)
        return [item.memory_id for item in selection.select_recall(records, normalized, 6)]

    def test_existing_ranges_filter_current_unicode_punctuation_symbols_and_controls(self):
        categories = set()
        for start, end in RANGES:
            for point in range(start, end + 1):
                char = chr(point)
                category = unicodedata.category(char)
                categories.add(category)
                self.assertEqual(selection._cjk(char), category[0] not in 'PSC',
                                 f'U+{point:04X} {category} Unicode {unicodedata.unidata_version}')
        self.assertTrue({'Po', 'So', 'Mn', 'Lo'} <= categories)
        self.assertFalse(selection._cjk('a'))
        self.assertFalse(selection._cjk('😀'))

    def test_punctuation_and_symbols_do_not_form_or_join_ordinary_strong_features(self):
        for text, joined in (('北・岸・桥', '北岸桥'), ('カ・ナ・ミ', 'カナミ'),
                             ('北゠岸゠桥', '北岸桥'), ('䷀䷁䷂䷃', '北岸桥')):
            with self.subTest(text=text):
                self.assertEqual(self.keys('请回忆' + text + '的那件事', text, joined), [])
        for symbol in ('・', '゠', '䷀'):
            self.assertEqual(self.keys('请回忆北岸' + symbol + '木桥的经历', '北岸木桥'), [])

    def test_unassigned_codepoint_selected_from_current_database_breaks_run(self):
        unknown = next((chr(point) for start, end in RANGES for point in range(start, end + 1)
                        if unicodedata.category(chr(point)) == 'Cn'), None)
        if unknown is None:
            self.skipTest('当前Unicode数据库的既有范围没有Cn，不伪造该边界')
        self.assertEqual(unicodedata.category(unknown), 'Cn')
        self.assertFalse(selection._cjk(unknown))
        text = '北' + unknown + '岸' + unknown + '桥'
        self.assertEqual(self.keys('请回忆' + text + '的经历', text, '北岸桥'), [])

    def test_valid_scripts_nfkc_and_combining_marks_remain_matchable(self):
        for query, bullet in (('请回忆北岸木桥的经历', '北岸木桥'),
                              ('请回忆カナミヨ的经历', 'カナミヨ'),
                              ('请回忆한글기억的经历', '한글기억'),
                              ('请回忆北岸木桥与 lighthouse', '北岸木桥 lighthouse'),
                              ('请回忆ｶﾅﾐﾖ的经历', 'カナミヨ'),
                              ('请回忆か\u3099みよね的经历', 'がみよね'),
                              ('请回忆カ\u309aミヨ的经历', 'カ\u309aミヨ')):
            with self.subTest(query=query):
                self.assertEqual(self.keys(query, bullet), ['0'])
        self.assertEqual(unicodedata.category('\u309a'), 'Mn')
        self.assertTrue(selection._cjk('\u309a'))
        # 原始类别是So，但NFKC后成为合法假名，不能按raw类别全拒绝。
        self.assertEqual(unicodedata.category('㋐'), 'So')
        self.assertEqual(self.keys('请回忆㋐㋑㋒㋓的经历', 'アイウエ'), ['0'])

    def test_symbol_label_whitespace_normalization_remains_bidirectionally_compatible(self):
        for label, query in (('北・岸', '北 ・ 岸'), ('北 ・ 岸', '北・岸')):
            with self.subTest(label=label, query=query):
                record = self.record('label-only', '另一件普通事件')
                record.subjects = (SimpleNamespace(kind=SimpleNamespace(value='text'), text=label),)
                normalized = selection.validate_query(query, 6, 6)
                self.assertEqual([item.memory_id for item in selection.select_recall(
                    [record], normalized, 6)], ['label-only'])


if __name__ == '__main__':
    unittest.main()
