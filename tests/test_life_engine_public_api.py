"""Life Engine 公共 API：稳定导入面与懒加载边界。"""
from pathlib import Path
import subprocess
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime')]

import life_engine


class PublicApiTests(unittest.TestCase):
    def test_version_matches_pyproject(self):
        data = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
        self.assertEqual(life_engine.__version__, data['project']['version'])

    def test_exports_are_lazy_but_available(self):
        for name in ('MemoryRuntime', 'StoryRuntime', 'LivingRuntime',
                     'defaults', 'load', 'DomainError'):
            self.assertTrue(hasattr(life_engine, name), name)

    def test_defaults_returns_mapping(self):
        config = life_engine.defaults('assistant')
        self.assertIsInstance(config, dict)
        self.assertIn('agent_id', config)

    def test_unknown_attribute_raises(self):
        with self.assertRaises(AttributeError):
            life_engine.not_a_public_name

    def test_import_does_not_load_host_adapters(self):
        code = ("import sys; sys.path.insert(0, 'runtime'); import life_engine; "
                "print([m for m in sys.modules if 'hermes' in m])")
        done = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', code],
                              cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), '[]')

    def test_example_runs(self):
        done = subprocess.run([sys.executable, '-B', '-X', 'utf8',
                               str(ROOT / 'examples' / 'minimal_host.py')],
                              cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('version:', done.stdout)


if __name__ == '__main__':
    unittest.main()
