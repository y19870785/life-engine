"""记忆 provider 安装器：冻结、配置追加、幂等与留痕。"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'tools'))

import hermes_memory_install as installer  # noqa: E402

CONFIG = 'model:\n  provider: deepseek\n  default: deepseek-v4-flash\n'


class InstallerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='lew-mem-install-')
        self.addCleanup(directory.cleanup)
        base = Path(directory.name).resolve()
        self.profile = base / 'profile'
        self.profile.mkdir()
        self.config = self.profile / 'config.yaml'
        self.config.write_text(CONFIG, encoding='utf-8')
        self.root = base / 'store'

    def run_tool(self, *extra):
        argv = ['hermes_memory_install.py',
                '--profile-home', str(self.profile),
                '--character-name', '测试角色',
                '--runtime', str(ROOT / 'runtime'),
                '--root', str(self.root), *extra]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), \
                unittest.mock.patch.object(sys, 'argv', argv):
            code = installer.main()
        return code, out.getvalue()

    def test_dry_run_changes_nothing(self):
        code, out = self.run_tool('--dry-run')
        self.assertEqual(code, 0)
        plan = json.loads(out)
        self.assertTrue(plan['dry_run'])
        self.assertFalse(plan['config_already_has_memory'])
        self.assertEqual(self.config.read_text(encoding='utf-8'), CONFIG)
        self.assertFalse((self.profile / 'plugins' / 'life_engine').exists())

    def test_install_appends_memory_and_backs_up_config(self):
        code, out = self.run_tool('--skip-verify')
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertIn('memory:', self.config.read_text(encoding='utf-8'))
        self.assertIn('provider: life_engine', self.config.read_text(encoding='utf-8'))
        backup = Path(report['config_backup'])
        self.assertTrue(backup.is_file())
        self.assertEqual(backup.read_text(encoding='utf-8'), CONFIG)
        plugin = self.profile / 'plugins' / 'life_engine'
        self.assertTrue((plugin / 'recall_service.py').is_file())
        self.assertTrue((plugin / 'settings.json').is_file())
        installed = json.loads((plugin / 'installed.json').read_text(encoding='utf-8'))
        self.assertEqual(installed['character_name'], '测试角色')
        settings = json.loads((plugin / 'settings.json').read_text(encoding='utf-8'))
        self.assertEqual(settings['profile_home'], str(self.profile),
                         '必须写入 profile_home，provider 不能靠环境变量猜')

    def test_second_run_does_not_duplicate_memory_block(self):
        self.run_tool('--skip-verify')
        after_first = self.config.read_text(encoding='utf-8')
        code, out = self.run_tool('--skip-verify')
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(out)['config_already_has_memory'])
        self.assertEqual(self.config.read_text(encoding='utf-8'), after_first)

    def test_provider_is_frozen_by_content_hash(self):
        code, out = self.run_tool('--skip-verify')
        self.assertEqual(code, 0)
        report = json.loads(out)
        frozen = Path(report['freeze_to'])
        self.assertTrue(frozen.is_dir())
        self.assertEqual(frozen.name, report['provider_source_sha256'][:8])
        self.assertEqual(installer.digest(frozen), installer.digest(installer.source_dir()))

    def test_missing_profile_fails_cleanly(self):
        argv = ['hermes_memory_install.py', '--profile-home', str(self.profile / 'nope'),
                '--character-name', 'x', '--runtime', str(ROOT / 'runtime'),
                '--root', str(self.root)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), \
                unittest.mock.patch.object(sys, 'argv', argv):
            code = installer.main()
        self.assertEqual(code, 1)
        self.assertIn('PROFILE_NOT_FOUND', out.getvalue())


if __name__ == '__main__':
    unittest.main()
