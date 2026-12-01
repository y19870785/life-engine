"""共享用户身份：Profile 覆盖 > 全局 > 卡片；非法配置只忽略不打断回合。"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))

from life_engine import hermes_card_native_hook as hook  # noqa: E402


class UserIdentityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='lew-user-identity-')
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.global_home = self.home / 'global'
        self.global_home.mkdir()

    def write(self, path, payload):
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')

    def identity(self):
        with mock.patch('pathlib.Path.home', return_value=self.global_home):
            return hook.user_identity(self.home)

    def test_profile_file_overrides_global(self):
        self.write(self.global_home / '.life-engine-user-identity.json',
                   {'user_name': '全局名'})
        self.write(self.home / '.life-engine-user-identity.json',
                   {'user_name': '超哥', 'user_persona': '成年男性'})
        result = self.identity()
        self.assertEqual(result['user_name'], '超哥')
        self.assertEqual(result['user_persona'], '成年男性')
        self.assertTrue(result['source'].endswith('.life-engine-user-identity.json'))

    def test_global_file_used_when_profile_missing(self):
        self.write(self.global_home / '.life-engine-user-identity.json',
                   {'user_name': '超哥'})
        result = self.identity()
        self.assertEqual(result['user_name'], '超哥')
        self.assertIsNone(result['user_persona'], '未提供 persona 时应保持为 None（继承卡片）')

    def test_absent_file_returns_none(self):
        self.assertIsNone(self.identity())

    def test_malformed_file_is_ignored_not_raised(self):
        (self.home / '.life-engine-user-identity.json').write_text('{not json', encoding='utf-8')
        self.assertIsNone(self.identity())

    def test_invalid_name_is_ignored(self):
        self.write(self.home / '.life-engine-user-identity.json', {'user_name': 123})
        self.assertIsNone(self.identity())

    def test_oversized_file_is_ignored(self):
        big = self.home / '.life-engine-user-identity.json'
        big.write_bytes(b'x' * (16384 + 1))
        self.assertIsNone(self.identity())


if __name__ == '__main__':
    unittest.main()
