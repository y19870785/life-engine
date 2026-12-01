"""轮次 UTF-8 上限：实际持久正文、码点边界及幂等重试。"""
from datetime import datetime, timezone
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))
from recall_service import MAX_TURN_BYTES, RecallService  # noqa: E402

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


class TurnByteLimitTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='le-turn-bytes-synthetic-')
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        profile = base / 'synthetic-profile'
        profile.mkdir()
        self.service = RecallService(ROOT / 'runtime', base / 'store', profile,
                                     '合成角色', clock=lambda: NOW)
        self.service.ensure()

    def persisted(self, text, role='user'):
        receipt = self.service.remember_turn(role, text, at=NOW)
        return self.service._memory.get_memory(self.service._rp_owner, receipt.memory_id)

    def test_multibyte_persisted_text_never_exceeds_byte_limit(self):
        for text in ('汉' * 401, '🌧' * 301, 'a中😀' * 151, 'a' * 1198 + '中尾'):
            with self.subTest(prefix=text[:8]):
                record = self.persisted(text)
                self.assertLessEqual(len(record.content.encode('utf-8')), MAX_TURN_BYTES)
                self.assertTrue(text.startswith(record.content))
                self.assertEqual(record.content.encode('utf-8').decode('utf-8'), record.content)
        self.assertEqual(self.persisted('a' * 1198 + '中尾').content, 'a' * 1198)

    def test_exact_1200_byte_inputs_and_ascii_boundary_are_preserved(self):
        for text in ('x' * 1200, '汉' * 400, '🌧' * 300, 'a中😀' * 150):
            with self.subTest(prefix=text[:8]):
                self.assertEqual(len(text.encode('utf-8')), MAX_TURN_BYTES)
                self.assertEqual(self.persisted(text).content, text)
        self.assertEqual(self.persisted('x' * 1201).content, 'x' * 1200)

    def test_normalization_short_text_and_source_semantics_are_preserved(self):
        for role, source, reality in (('user', 'user_report', 'user_claimed_fact'),
                                      ('assistant', 'model', 'fictional')):
            record = self.persisted('  合成\t正文\n与 emoji 😀  ', role)
            self.assertEqual(record.content, '合成 正文 与 emoji 😀')
            self.assertEqual(record.provenance.source_type.value, source)
            self.assertEqual(record.provenance.reality_status.value, reality)
            self.assertEqual(record.provenance.canon_status.value, 'accepted')
            self.assertEqual([audience.kind.value for audience in record.audience], ['world'])

    def test_same_stamp_same_truncated_body_is_idempotent(self):
        first = self.service.remember_turn('user', '汉' * 400 + '甲', at=NOW)
        second = self.service.remember_turn('user', '汉' * 400 + '乙', at=NOW)
        repeated = self.service.remember_turn('user', '汉' * 400 + '甲', at=NOW)
        self.assertEqual(first.memory_id, second.memory_id)
        self.assertEqual(first.memory_id, repeated.memory_id)
        records = self.service._memory.scan_owner_memory(self.service._rp_owner).records
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].content, '汉' * 400)


if __name__ == '__main__':
    unittest.main()
