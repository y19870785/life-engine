"""安装器参数测试只使用临时合成目录，不访问默认 Home 或真实 Host。"""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import hermes_memory_install as installer  # noqa: E402

PRIVATE = 'PRIVATE_INSTALL_ARGUMENT_AND_BODY'
INVALID = {'status': 'FAILED', 'error': 'ARGUMENT_INVALID'}


class InstallArgumentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='le-install-argument-')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.profile = self.base / 'profile space'
        self.profile.mkdir()
        (self.profile / 'config.yaml').write_text('model: synthetic\n', encoding='utf-8')
        self.runtime = self.base / 'runtime space'
        self.runtime.mkdir()
        self.store = self.base / 'store space'

    def args(self):
        return ['--root', str(self.store), '--runtime', str(self.runtime),
                '--profile-home', str(self.profile), '--character-name', '合成角色', '--skip-verify']

    def main(self, args):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, 'argv', ['installer', *args]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = installer.main()
        self.assertEqual(err.getvalue(), '')
        return code, out.getvalue()

    def tree(self):
        return {str(p.relative_to(self.base)): p.read_bytes() if p.is_file() else None
                for p in self.base.rglob('*')}

    def test_empty_or_blank_targets_and_parser_errors_do_not_access_business(self):
        requests = []
        for key in ('--root', '--runtime', '--profile-home'):
            for value in ('', ' ', '\t\n'):
                args = self.args()
                args[args.index(key) + 1] = value
                requests.append(args)
        requests.extend(([], ['--profile-home', PRIVATE],
                         ['--character-name', PRIVATE], ['--profile-home'],
                         [*self.args(), '--unknown=' + PRIVATE], [*self.args(), PRIVATE],
                         ['--profile-h', PRIVATE, '--character-name', 'x'],
                         [*self.args(), '--dry'], [*self.args(), '--skip-v']))
        for args in requests:
            with self.subTest(args=args), contextlib.ExitStack() as stack:
                spies = [stack.enter_context(patch.object(installer, name, side_effect=AssertionError(PRIVATE)))
                         for name in ('Path', 'source_dir', 'digest', 'freeze', 'verify')]
                code, raw = self.main(args)
                self.assertEqual((code, json.loads(raw)), (1, INVALID))
                self.assertEqual(len(raw.splitlines()), 1)
                self.assertNotIn(PRIVATE, raw)
                for spy in spies:
                    spy.assert_not_called()

    def test_help_obeys_argparse_action_order_and_opens_nothing(self):
        for args in (['--help'], ['--help', '--profile-home']):
            out, err = io.StringIO(), io.StringIO()
            with (patch.object(sys, 'argv', ['installer', *args]),
                  patch.object(installer, 'Path') as paths,
                  patch.object(installer, 'source_dir') as source,
                  contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
                with self.assertRaises(SystemExit) as stopped:
                    installer.main()
            self.assertEqual(stopped.exception.code, 0)
            self.assertIn('--profile-home', out.getvalue())
            self.assertEqual(err.getvalue(), '')
            paths.assert_not_called()
            source.assert_not_called()
        code, raw = self.main(['--profile-home', '--help'])
        self.assertEqual((code, json.loads(raw)), (1, INVALID))

    def test_omitted_root_and_runtime_use_explicitly_patched_temporary_defaults(self):
        with (patch.object(installer, 'DEFAULT_ROOT', str(self.store)),
              patch.object(installer, 'DEFAULT_RUNTIME', str(self.runtime)),
              patch.object(installer, 'verify', return_value={'available': True}) as verified):
            code, raw = self.main(['--profile-home', str(self.profile), '--character-name', '合成角色'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(raw)['profile'], str(self.profile))
        verified.assert_called_once_with(str(self.runtime), self.store, self.profile, '合成角色')
        settings = json.loads((self.profile / 'plugins/life_engine/settings.json').read_text(encoding='utf-8'))
        self.assertEqual(settings['root'], str(self.store))
        self.assertEqual(settings['runtime_path'], str(self.runtime))

    def test_nonempty_surrounding_space_is_not_trimmed_by_guard(self):
        args = self.args()
        args[args.index('--profile-home') + 1] = ' profile with outer spaces '
        with patch.object(installer, 'Path', side_effect=RuntimeError('synthetic stop')) as paths:
            with self.assertRaises(RuntimeError):
                self.main(args)
        paths.assert_called_once_with(' profile with outer spaces ')

    def process(self, args):
        return subprocess.run([sys.executable, '-B', '-X', 'utf8', str(ROOT / 'tools/hermes_memory_install.py'), *args],
                              cwd=self.base, capture_output=True, text=True, encoding='utf-8', timeout=30)

    def test_actual_cli_invalid_paths_keep_cwd_profile_cache_and_backups_unchanged(self):
        # 诱饵cwd同时是合法Profile与runtime目录，仍须先拒绝显式空目标。
        (self.base / 'config.yaml').write_text('model: bait\n', encoding='utf-8')
        for key in ('--root', '--runtime', '--profile-home'):
            for value in ('', ' \t'):
                args = ['--root', str(self.store), '--runtime', str(self.base),
                        '--profile-home', str(self.base), '--character-name', '合成角色', '--skip-verify']
                args[args.index(key) + 1] = value
                with self.subTest(key=key, value=repr(value)):
                    before = self.tree()
                    result = self.process(args)
                    self.assertEqual(self.tree(), before)
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stderr, '')
                    self.assertEqual(json.loads(result.stdout), INVALID)
                    self.assertEqual(len(result.stdout.splitlines()), 1)
                    self.assertNotIn(str(self.base), result.stdout)
        for args in ([], [*self.args(), '--unknown=' + PRIVATE], [*self.args(), '--runt', PRIVATE]):
            result = self.process(args)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stderr, '')
            self.assertEqual(json.loads(result.stdout), INVALID)
            self.assertNotIn(PRIVATE, result.stdout)

    def test_actual_absolute_relative_and_dot_paths_install_and_dry_run_stays_clean(self):
        before = self.tree()
        result = self.process([*self.args(), '--dry-run'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)['dry_run'])
        self.assertEqual(self.tree(), before)
        result = self.process(self.args())
        self.assertEqual(result.returncode, 0, result.stderr)
        args = ['--root', self.store.name, '--runtime', '.', '--profile-home', self.profile.name,
                '--character-name', '', '--skip-verify']
        result = self.process(args)
        self.assertEqual(result.returncode, 0, result.stderr)
        settings = json.loads((self.profile / 'plugins/life_engine/settings.json').read_text(encoding='utf-8'))
        self.assertEqual(settings['runtime_path'], '.')
        self.assertEqual(settings['character_name'], '')
        self.assertEqual(len(list(self.profile.glob('config.yaml.bak-*'))), 1)


if __name__ == '__main__':
    unittest.main()
