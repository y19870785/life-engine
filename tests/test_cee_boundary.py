"""CEE 依赖边界：独立包不得引用 Life Engine 核心、宿主或第三方库。"""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT)]
PACKAGE = ROOT / 'cee'
FORBIDDEN_PREFIXES = ('runtime.life_engine', 'integrations', 'hermes', 'tools',
                      'requests', 'numpy', 'pandas', 'yaml')
EXEMPT = {(PACKAGE / 'adapters' / 'x2_model_adapter.py').resolve()}
IMPORT = re.compile(r'^\s*(?:from|import)\s+([A-Za-z_][\w.]*)', re.MULTILINE)


def modules():
    return sorted(path for path in PACKAGE.rglob('*.py') if '__pycache__' not in path.parts)


class BoundaryTests(unittest.TestCase):
    def test_no_forbidden_imports(self):
        violations = []
        for path in modules():
            if path.resolve() in EXEMPT:
                continue
            for name in IMPORT.findall(path.read_text(encoding='utf-8')):
                if name.startswith(FORBIDDEN_PREFIXES):
                    violations.append('%s: %s' % (path.name, name))
        self.assertEqual(violations, [])

    def test_public_api_is_exported(self):
        import cee
        for name in ('Store', 'CognitionRecord', 'ExperienceEvent', 'validate_proposal',
                     'retrieve', 'should_reflect', 'ModelPort'):
            self.assertTrue(hasattr(cee, name), name)

    def test_package_does_not_import_tools_module(self):
        import cee
        self.assertFalse(any(name.startswith('tools') for name in sys.modules))


if __name__ == '__main__':
    unittest.main()
