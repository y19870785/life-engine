"""冻结缓存仅在临时三文件源/配置上验收，不接真实 Host。"""
import contextlib
import io
import json
from pathlib import Path
import shutil
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import hermes_memory_install as installer  # noqa: E402


class InstallCacheTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='le-cache-synthetic-')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.source = self.base / 'source'
        self.source.mkdir()
        for name in installer.FILES:
            (self.source / name).write_text('synthetic ' + name, encoding='utf-8')
        self.root = self.base / 'store'
        self.expected = installer.digest(self.source)
        self.target = self.root / 'provider' / self.expected[:8]
        self.profile = self.base / 'profile'
        self.profile.mkdir()
        (self.profile / 'config.yaml').write_text('model: synthetic\n', encoding='utf-8')
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir()

    def tree(self, path):
        if not path.exists():
            return None
        return {str(p.relative_to(path)): p.read_bytes() if p.is_file() else None
                for p in path.rglob('*')}

    def main(self, *extra):
        out, err = io.StringIO(), io.StringIO()
        args = ['installer', '--root', str(self.root), '--profile-home', str(self.profile),
                '--runtime', str(self.runtime), '--character-name', '合成角色', '--skip-verify', *extra]
        with (patch.object(installer, 'source_dir', return_value=self.source),
              patch.object(sys, 'argv', args), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            code = installer.main()
        self.assertEqual(err.getvalue(), '')
        return code, json.loads(out.getvalue())

    def assert_rejected(self):
        before = self.tree(self.profile), self.tree(self.root)
        code, report = self.main()
        self.assertEqual((code, report), (1, {'status': 'FAILED', 'error': 'PROVIDER_CACHE_INVALID'}))
        self.assertEqual((self.tree(self.profile), self.tree(self.root)), before)
        self.assertNotIn(str(self.base), json.dumps(report))

    def test_correct_cache_reuse_and_repeat_install_keep_complete_digest(self):
        first, version = installer.freeze(self.source, self.root)
        before = self.tree(first)
        self.assertEqual(installer.freeze(self.source, self.root), (first, version))
        self.assertEqual(self.tree(first), before)
        self.assertEqual(installer.digest(first), self.expected)
        self.assertEqual(version, self.expected[:8])
        self.assertEqual(self.main()[0], 0)
        self.assertEqual(self.main()[0], 0)
        destination = self.profile / 'plugins/life_engine'
        self.assertEqual(installer.digest(destination), self.expected)
        self.assertEqual(len(list(self.profile.glob('config.yaml.bak-*'))), 1)

    def test_mutated_missing_and_wrong_type_cache_reject_before_profile_writes(self):
        installer.freeze(self.source, self.root)
        file = self.target / installer.FILES[0]
        for fault in ('changed', 'missing', 'directory'):
            with self.subTest(fault=fault):
                if fault == 'changed':
                    file.write_bytes(b'PRIVATE_CACHE_BODY')
                elif fault == 'missing':
                    file.unlink()
                else:
                    file.unlink()
                    file.mkdir()
                self.assert_rejected()
                if file.is_dir():
                    file.rmdir()
                shutil.copy2(self.source / file.name, file)

    def test_wrong_type_branch_and_target_are_preserved(self):
        self.root.mkdir()
        branch = self.root / 'provider'
        branch.write_bytes(b'branch sentinel')
        self.assert_rejected()
        branch.unlink()
        branch.mkdir()
        self.target.write_bytes(b'target sentinel')
        self.assert_rejected()

    def test_same_hash8_prefix_requires_full_digest_and_unreadable_cache_rejects(self):
        installer.freeze(self.source, self.root)
        original = installer.digest
        with patch.object(installer, 'digest', side_effect=lambda p: self.expected[:8] + 'f' * 56 if p == self.target else original(p)):
            self.assert_rejected()
        read = Path.read_bytes
        def unreadable(path):
            if path == self.target / installer.FILES[0]:
                raise PermissionError('PRIVATE_IO_PATH')
            return read(path)
        # 快照在注入外获取，避免测试本身读不可读替身。
        before = self.tree(self.profile), self.tree(self.root)
        with patch.object(Path, 'read_bytes', unreadable):
            code, report = self.main()
        self.assertEqual((code, report), (1, {'status': 'FAILED', 'error': 'PROVIDER_CACHE_INVALID'}))
        self.assertEqual((self.tree(self.profile), self.tree(self.root)), before)

    def test_stage_copy_failure_and_source_drift_never_claim_target(self):
        original = shutil.copy2
        def fail_copy(src, dst, *args, **kwargs):
            original(src, dst, *args, **kwargs)
            raise OSError('PRIVATE_COPY_PATH')
        with patch.object(shutil, 'copy2', fail_copy):
            code, report = self.main()
        self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        self.assertFalse(self.target.exists())
        def drift_copy(src, dst, *args, **kwargs):
            result = original(src, dst, *args, **kwargs)
            Path(dst).write_bytes(b'drift')
            return result
        with patch.object(shutil, 'copy2', drift_copy):
            code, report = self.main()
        self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        self.assertFalse(self.target.exists())
        self.assertFalse((self.profile / 'plugins').exists())

    def test_target_claim_conflict_never_overwrites_existing_empty_directory(self):
        original = Path.mkdir
        raced = []
        def mkdir(path, *args, **kwargs):
            if path == self.target and not raced:
                raced.append(True)
                original(path)
            return original(path, *args, **kwargs)
        with patch.object(Path, 'mkdir', mkdir):
            code, report = self.main()
        self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        self.assertTrue(self.target.is_dir())
        self.assertEqual(list(self.target.iterdir()), [])
        self.assert_rejected()

    def test_exclusive_file_conflict_partial_failure_and_complete_residual(self):
        original = Path.open
        conflict = self.target / installer.FILES[0]
        def opened(path, mode='r', *args, **kwargs):
            if path == conflict and mode == 'xb':
                with original(path, 'wb') as stream:
                    stream.write(b'competing sentinel')
            return original(path, mode, *args, **kwargs)
        with patch.object(Path, 'open', opened):
            code, report = self.main()
        self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        self.assertEqual(conflict.read_bytes(), b'competing sentinel')
        self.assert_rejected()
        # 合成完整残留，不通过freeze修补失败目录；测试夹具手动提供完整内容。
        for name in installer.FILES:
            shutil.copy2(self.source / name, self.target / name)
        self.assertEqual(installer.freeze(self.source, self.root)[0], self.target)

    def test_stage_cleanup_identity_change_retains_replacement_and_original(self):
        created = []
        original_stage = tempfile.mkdtemp
        def mkdtemp(*args, **kwargs):
            path = original_stage(*args, **kwargs)
            created.append(Path(path))
            return path
        def replace_stage(src, dst, *args, **kwargs):
            stage = Path(dst).parent
            stage.rename(stage.with_name(stage.name + '-original'))
            stage.mkdir()
            (stage / 'sentinel').write_bytes(b'not owned')
            raise OSError('PRIVATE_COPY')
        with patch.object(tempfile, 'mkdtemp', mkdtemp), patch.object(shutil, 'copy2', replace_stage):
            code, report = self.main()
        self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        self.assertEqual(len(created), 1)
        self.assertEqual((created[0] / 'sentinel').read_bytes(), b'not owned')
        self.assertTrue(created[0].with_name(created[0].name + '-original').is_dir())
        self.assertFalse(self.target.exists())

    def test_final_digest_failure_keeps_partial_target_and_cleanup_failure_does_not_mask(self):
        original = shutil.copyfileobj
        def corrupted(source, destination, *args, **kwargs):
            original(source, destination, *args, **kwargs)
            destination.write(b'corrupt after copy')
        with patch.object(shutil, 'copyfileobj', corrupted):
            code, report = self.main()
        self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        self.assertTrue(self.target.is_dir())
        self.assert_rejected()
        other_root = self.base / 'cleanup failure store'
        original_copy = shutil.copy2
        def copied(src, dst, *args, **kwargs):
            original_copy(src, dst, *args, **kwargs)
            raise OSError('PRIVATE_PRIMARY')
        with patch.object(shutil, 'copy2', copied), patch.object(Path, 'unlink', side_effect=PermissionError('PRIVATE_CLEANUP')):
            with self.assertRaises(installer.ProviderCacheError) as rejected:
                installer.freeze(self.source, other_root)
        self.assertEqual(str(rejected.exception), '')
        self.assertEqual(len(list((other_root / 'provider').glob('.stage-*'))), 1)

    def test_reparse_and_dangling_entries_simulated_without_host_access(self):
        installer.freeze(self.source, self.root)
        original = Path.lstat
        for chosen in (self.root / 'provider', self.target, self.target / installer.FILES[0]):
            def lstat(path, *args, **kwargs):
                result = original(path, *args, **kwargs)
                if path == chosen:
                    return SimpleNamespace(st_mode=result.st_mode, st_file_attributes=0x400,
                                           st_dev=result.st_dev, st_ino=result.st_ino)
                return result
            with self.subTest(chosen=chosen), patch.object(Path, 'lstat', lstat):
                code, report = self.main()
                self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))
        for chosen in (self.root / 'provider', self.target, self.target / installer.FILES[0]):
            def dangling(path, *args, **kwargs):
                if path == chosen:
                    return SimpleNamespace(st_mode=stat.S_IFLNK | 0o777)
                return original(path, *args, **kwargs)
            with self.subTest(chosen=chosen), patch.object(Path, 'lstat', dangling):
                code, report = self.main()
                self.assertEqual((code, report['error']), (1, 'PROVIDER_CACHE_INVALID'))

    def test_actual_symlink_cache_file_is_rejected_when_platform_allows(self):
        installer.freeze(self.source, self.root)
        chosen = self.target / installer.FILES[0]
        chosen.unlink()
        try:
            chosen.symlink_to(self.source / chosen.name)
        except OSError as exc:
            self.skipTest('实际symlink权限不可用：' + type(exc).__name__)
        self.assert_rejected()

    def test_dry_run_creates_no_cache_plugin_or_backup(self):
        before = self.tree(self.profile)
        code, report = self.main('--dry-run')
        self.assertEqual(code, 0)
        self.assertTrue(report['dry_run'])
        self.assertFalse(self.root.exists())
        self.assertEqual(self.tree(self.profile), before)

    def test_source_drift_between_plan_and_freeze_rejects_before_any_profile_write(self):
        before = self.tree(self.profile)
        original = installer.freeze
        def changed_source(src, root):
            (src / installer.FILES[0]).write_bytes(b'changed after plan digest')
            return original(src, root)
        with patch.object(installer, 'freeze', changed_source):
            code, report = self.main()
        self.assertEqual((code, report), (1, {'status': 'FAILED', 'error': 'PROVIDER_CACHE_INVALID'}))
        self.assertEqual(self.tree(self.profile), before)
        self.assertFalse((self.profile / 'plugins').exists())
        self.assertEqual(list(self.profile.glob('config.yaml.bak-*')), [])
        current = installer.digest(self.source)
        with (patch.object(installer, 'freeze', return_value=(self.root / 'provider' / current[:8], current[:8])),
              patch.object(installer, '_verify_cache', side_effect=OSError('PRIVATE_FINAL_CHECK'))):
            code, report = self.main()
        self.assertEqual((code, report), (1, {'status': 'FAILED', 'error': 'PROVIDER_CACHE_INVALID'}))
        self.assertEqual(self.tree(self.profile), before)


if __name__ == '__main__':
    unittest.main()
