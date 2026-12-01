"""包装层只使用复制插件、临时配置和替身，不读取真实 Hermes Home。"""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
FILES = ('__init__.py', 'recall_service.py', 'plugin.yaml')
TARGET = dict(runtime_path='runtime space', root='store space', profile_home='profile space')
ENV = dict(LIFE_ENGINE_RUNTIME='bait-runtime', LIFE_ENGINE_RECALL_ROOT='bait-root',
           HERMES_PROFILE_DIR='bait-profile')


class StubService:
    def __init__(self):
        self.calls = []
        self.ready = True
        self.fail = ''
        self.rendered = '安全的合成回忆'

    def _call(self, name, *args):
        self.calls.append((name, args))
        if self.fail == name:
            raise RuntimeError('SECRET-PATH-AND-BODY')

    def available(self):
        self._call('available')
        return self.ready

    def recall(self, query):
        self._call('recall', query)
        return ['synthetic']

    def render(self, records):
        self._call('render', records)
        return self.rendered

    def remember_turn(self, *args):
        self._call('remember', *args)

    def flush_recall(self):
        self._call('flush')

    def unavailable_reason(self):
        raise AssertionError('不得读取自由文本诊断')


class ProviderConfigTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='le-provider-config-')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.package = self.base / 'copied_provider'
        self.package.mkdir()
        for name in FILES:
            shutil.copy2(ROOT / 'integrations/hermes_memory' / name, self.package / name)
        name = '_rr_provider_config_' + self.base.name.replace('-', '_')
        spec = importlib.util.spec_from_file_location(
            name, self.package / '__init__.py', submodule_search_locations=[str(self.package)])
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        self.addCleanup(lambda: [sys.modules.pop(k, None) for k in list(sys.modules)
                                 if k == name or k.startswith(name + '.')])
        sdk = types.ModuleType('agent.memory_provider')
        sdk.MemoryProvider = type('MemoryProvider', (), {})
        with mock.patch.dict(sys.modules, {'agent': types.ModuleType('agent'),
                                          'agent.memory_provider': sdk}):
            spec.loader.exec_module(module)
            self.assertEqual(Path(sys.modules[module.RecallService.__module__].__file__).resolve(),
                             (self.package / 'recall_service.py').resolve())
        self.module = module
        self.settings = self.package / 'settings.json'
        self.service = StubService()
        self.factory = mock.Mock(return_value=self.service)
        module.RecallService = self.factory
        # 所有配置环境均为合成值；任何默认 Home 展开立即失败。
        self.environment = mock.patch.dict(os.environ, ENV, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.home_guard = mock.patch.object(module.os.path, 'expanduser',
                                           side_effect=AssertionError('DEFAULT HOME ACCESS'))
        self.home_guard.start()
        self.addCleanup(self.home_guard.stop)

    def configure(self, value=None):
        self.settings.write_text(json.dumps(TARGET if value is None else value), encoding='utf-8')

    def disabled(self, reason):
        provider = self.module.LifeEngineMemoryProvider()
        self.assertFalse(provider.is_available())
        self.assertIsNone(provider.initialize('session'))
        self.assertEqual(provider.prefetch('SECRET-QUERY'), '')
        self.assertIsNone(provider.sync_turn('SECRET-USER', 'SECRET-ASSISTANT'))
        self.assertIsNone(provider.on_session_end([]))
        self.assertIsNone(provider.on_session_switch('next', reset=True))
        self.assertEqual(provider.get_tool_schemas(), [])
        self.assertEqual(provider.system_prompt_block(), '')
        self.assertIsNone(provider.recall_status())
        self.assertEqual(provider.identity_signature(), {})
        self.assertEqual(provider.unavailable_reason(), reason)
        self.factory.assert_not_called()
        self.assertEqual(self.service.calls, [])
        return provider

    def test_complete_settings_authoritative_snapshot_and_lazy_creation(self):
        self.configure(dict(TARGET, character_name='角色', extra='ignored'))
        provider = self.module.LifeEngineMemoryProvider()
        self.factory.assert_not_called()
        os.environ.update({k: 'changed' for k in ENV})
        self.configure(dict(TARGET, root='changed-file'))
        self.assertTrue(provider.is_available())
        self.factory.assert_called_once_with(*TARGET.values(), '角色', auto_record=True)
        self.assertEqual(provider.identity_signature(), {'life_engine_root': TARGET['root']})
        self.assertEqual(provider.unavailable_reason(), '')

    def test_missing_settings_requires_all_three_explicit_environment_targets(self):
        provider = self.module.LifeEngineMemoryProvider()
        self.assertTrue(provider.is_available())
        self.factory.assert_called_once_with(*ENV.values(), '', auto_record=True)
        for missing in ENV:
            with self.subTest(missing=missing), mock.patch.dict(os.environ, ENV, clear=True):
                os.environ.pop(missing)
                self.factory.reset_mock()
                self.service.calls.clear()
                self.disabled('CONFIG_MISSING_TARGET')

    def test_invalid_json_utf8_and_non_object_do_not_fall_back(self):
        for raw in (b'{bad', b'\xff', b'[]', b'null', b'9', b'"text"', b'true'):
            with self.subTest(raw=raw):
                self.settings.write_bytes(raw)
                self.disabled('CONFIG_INVALID')

    def test_incomplete_settings_never_use_bait_environment(self):
        for key in TARGET:
            config = dict(TARGET)
            config.pop(key)
            with self.subTest(key=key):
                self.configure(config)
                self.disabled('CONFIG_MISSING_TARGET')

    def test_invalid_paths_and_optional_fields(self):
        bad = ('', ' ', ' leading', 'trailing ', 'nul\0path', '\ud800', 1, False, [], None)
        for key in TARGET:
            for value in bad:
                with self.subTest(key=key, value=repr(value)):
                    self.configure(dict(TARGET, **{key: value}))
                    self.disabled('CONFIG_INVALID')
        for key, values in (('auto_record', ('false', 0, 1, None, [])),
                            ('character_name', (None, 0, False, []))):
            for value in values:
                with self.subTest(key=key, value=value):
                    self.configure(dict(TARGET, **{key: value}))
                    self.disabled('CONFIG_INVALID')

    def test_settings_read_failure_directory_and_dangling_entry_fail_closed(self):
        self.configure()
        with mock.patch.object(Path, 'read_text', side_effect=PermissionError('SECRET')):
            self.disabled('CONFIG_READ_FAILED')
        self.settings.unlink()
        self.settings.mkdir()
        self.disabled('CONFIG_READ_FAILED')
        self.settings.rmdir()
        # Windows 无符号链接权限时，显式模拟 lstat 成功/read 缺失；不能当入口缺失。
        with mock.patch.object(Path, 'lstat', return_value=object()), \
                mock.patch.object(Path, 'read_text', side_effect=FileNotFoundError('dangling')):
            self.disabled('CONFIG_READ_FAILED')

    def test_relative_and_tilde_paths_are_not_probed_or_expanded(self):
        self.configure(dict(runtime_path='./runtime', root='~/explicit', profile_home='../profile'))
        with mock.patch.object(Path, 'exists', side_effect=AssertionError('target probe')):
            provider = self.module.LifeEngineMemoryProvider()
        self.factory.assert_not_called()
        self.assertTrue(provider.is_available())
        self.factory.assert_called_once_with('./runtime', '~/explicit', '../profile', '', auto_record=True)

    def test_configuration_only_probes_settings_entry_and_lstat_failure_is_not_absence(self):
        self.configure()
        original_lstat, original_read = Path.lstat, Path.read_text
        touched = []
        def lstat(path, *args, **kwargs):
            touched.append(('lstat', path))
            self.assertEqual(Path(path).resolve(), self.settings.resolve())
            return original_lstat(path, *args, **kwargs)
        def read(path, *args, **kwargs):
            touched.append(('read', path))
            self.assertEqual(Path(path).resolve(), self.settings.resolve())
            return original_read(path, *args, **kwargs)
        with mock.patch.object(Path, 'lstat', lstat), mock.patch.object(Path, 'read_text', read):
            provider = self.module.LifeEngineMemoryProvider()
        # Windows 上父目录可能以 8.3 短路径（RUNNER~1）出现在 mock 记录里，
        # 与设置项的书写形式不同；比较前统一 resolve，断言内容不变。
        self.assertEqual([(kind, Path(path).resolve()) for kind, path in touched],
                         [('lstat', self.settings.resolve()), ('read', self.settings.resolve())])
        self.factory.assert_not_called()
        self.assertEqual(provider.unavailable_reason(), '')
        with mock.patch.object(Path, 'lstat', side_effect=OSError('SECRET-ENTRY')):
            self.disabled('CONFIG_READ_FAILED')

    def test_false_auto_record_keeps_reads_but_never_remembers_or_flushes(self):
        self.configure(dict(TARGET, auto_record=False))
        provider = self.module.LifeEngineMemoryProvider()
        self.assertEqual(provider.prefetch('query'), self.service.rendered)
        provider.sync_turn('user', 'assistant')
        provider.on_session_end([])
        provider.on_session_switch('next', reset=True)
        self.assertFalse(any(name in ('remember', 'flush') for name, _ in self.service.calls))
        self.factory.assert_called_once_with(*TARGET.values(), '', auto_record=False)

    def test_true_records_and_only_reset_switch_flushes(self):
        self.configure()
        provider = self.module.LifeEngineMemoryProvider()
        provider.initialize('initial')
        provider.sync_turn('user', 'assistant')
        provider.on_session_switch('next')
        self.assertEqual(sum(name == 'flush' for name, _ in self.service.calls), 0)
        provider.on_session_switch('reset', reset=True)
        provider.on_session_end([])
        self.assertEqual(sum(name == 'flush' for name, _ in self.service.calls), 2)
        self.assertEqual([args for name, args in self.service.calls if name == 'remember'],
                         [('user', 'user'), ('assistant', 'assistant')])

    def test_nonreset_and_recording_disabled_switch_do_not_probe_service(self):
        for auto_record, reset in ((True, False), (False, False), (False, True)):
            with self.subTest(auto_record=auto_record, reset=reset):
                self.configure(dict(TARGET, auto_record=auto_record))
                provider = self.module.LifeEngineMemoryProvider()
                provider.on_session_switch('next', reset=reset)
                self.assertEqual(provider._session_id, 'next')
                self.factory.assert_not_called()
                self.assertEqual(self.service.calls, [])

    def test_service_constructor_failure_each_callback_once_then_later_recovery(self):
        self.configure()
        provider = self.module.LifeEngineMemoryProvider()
        self.factory.side_effect = OSError('SECRET-PATH')
        callbacks = ((lambda: provider.is_available(), False),
                     (lambda: provider.initialize('a'), None),
                     (lambda: provider.prefetch('q'), ''),
                     (lambda: provider.sync_turn('u', 'a'), None),
                     (lambda: provider.on_session_end([]), None),
                     (lambda: provider.on_session_switch('b', reset=True), None))
        for callback, expected in callbacks:
            before = self.factory.call_count
            self.assertEqual(callback(), expected)
            self.assertEqual(self.factory.call_count, before + 1)
            self.assertEqual(provider.unavailable_reason(), 'SERVICE_UNAVAILABLE')
        self.factory.side_effect = None
        self.assertTrue(provider.is_available())
        self.assertEqual(provider.unavailable_reason(), '')
        self.assertEqual(self.factory.call_args.args[:3], tuple(TARGET.values()))

    def test_available_exception_and_nonbool_never_reach_memory_actions(self):
        self.configure()
        for value in (1, 'yes', [], None, False, object()):
            with self.subTest(value=repr(value)):
                self.service.calls.clear()
                self.service.ready = value
                provider = self.module.LifeEngineMemoryProvider()
                self.assertFalse(provider.is_available())
                provider.initialize('a')
                self.assertEqual(provider.prefetch('q'), '')
                provider.sync_turn('u', 'a')
                provider.on_session_end([])
                provider.on_session_switch('b', reset=True)
                self.assertTrue(all(name == 'available' for name, _ in self.service.calls))
                self.assertEqual(provider.unavailable_reason(), 'SERVICE_UNAVAILABLE')
        self.service.fail = 'available'
        provider = self.module.LifeEngineMemoryProvider()
        self.assertFalse(provider.is_available())
        self.assertIsNone(provider.initialize('a'))

    def test_callback_action_exceptions_and_render_type_are_isolated(self):
        self.configure()
        provider = self.module.LifeEngineMemoryProvider()
        for fail, callback, expected in (
                ('recall', lambda: provider.prefetch('q'), ''),
                ('render', lambda: provider.prefetch('q'), ''),
                ('remember', lambda: provider.sync_turn('u', 'a'), None),
                ('flush', lambda: provider.on_session_end([]), None),
                ('flush', lambda: provider.on_session_switch('x', reset=True), None)):
            with self.subTest(fail=fail):
                self.service.fail = fail
                self.service.calls.clear()
                self.assertEqual(callback(), expected)
                self.assertEqual(provider.unavailable_reason(), 'SERVICE_UNAVAILABLE')
                self.assertEqual(sum(name == 'available' for name, _ in self.service.calls), 1)
                self.assertEqual(sum(name == fail for name, _ in self.service.calls), 1)
        self.service.fail = ''
        for rendered in (None, 1, [], b'bytes'):
            self.service.rendered = rendered
            self.assertEqual(provider.prefetch('q'), '')

    def test_dependency_injection_does_not_read_any_config_or_environment(self):
        self.settings.write_bytes(b'{bad')
        with mock.patch.object(self.module, '_settings', side_effect=AssertionError('config read')), \
                mock.patch.object(self.module.os, 'environ', None):
            provider = self.module.LifeEngineMemoryProvider(service=self.service)
        self.assertTrue(provider.is_available())
        self.assertEqual(provider.identity_signature(), {})
        self.assertEqual(provider.prefetch('q'), self.service.rendered)
        provider.sync_turn('u', 'a')
        self.assertEqual(sum(name == 'remember' for name, _ in self.service.calls), 2)
        self.factory.assert_not_called()
        self.service.fail = 'available'
        self.assertFalse(provider.is_available())

    def test_injected_available_failure_isolated_for_every_lifecycle(self):
        provider = self.module.LifeEngineMemoryProvider(service=self.service)
        self.service.fail = 'available'
        for callback, expected in (
                (lambda: provider.is_available(), False),
                (lambda: provider.initialize('a'), None),
                (lambda: provider.prefetch('q'), ''),
                (lambda: provider.sync_turn('u', 'a'), None),
                (lambda: provider.on_session_end([]), None),
                (lambda: provider.on_session_switch('b', reset=True), None)):
            self.service.calls.clear()
            self.assertEqual(callback(), expected)
            self.assertEqual(self.service.calls, [('available', ())])
            self.assertEqual(provider.unavailable_reason(), 'SERVICE_UNAVAILABLE')
        self.factory.assert_not_called()

    def test_invalid_snapshot_cannot_recover_by_changed_file_or_environment(self):
        self.settings.write_bytes(b'[]')
        provider = self.disabled('CONFIG_INVALID')
        self.configure()
        self.assertFalse(provider.is_available())
        self.assertEqual(provider.unavailable_reason(), 'CONFIG_INVALID')
        self.factory.assert_not_called()

    def test_register_disabled_instance_and_registration_failure_are_safe(self):
        self.settings.write_bytes(b'[]')
        ctx = mock.Mock()
        self.assertIsNone(self.module.register(ctx))
        provider = ctx.register_memory_provider.call_args.args[0]
        self.assertFalse(provider.is_available())
        self.configure()
        captured = []
        def reject(provider):
            captured.append(provider)
            raise RuntimeError('SECRET-REGISTRATION')
        ctx.register_memory_provider.side_effect = reject
        self.assertIsNone(self.module.register(ctx))
        self.assertEqual(captured[0].unavailable_reason(), 'PROVIDER_REGISTRATION_FAILED')
        self.factory.assert_not_called()
        with mock.patch.object(self.module, 'LifeEngineMemoryProvider', side_effect=ValueError('SECRET')):
            self.assertIsNone(self.module.register(ctx))

    def test_process_control_exceptions_are_not_swallowed(self):
        self.configure()
        for error in (KeyboardInterrupt, SystemExit):
            with self.subTest(error=error):
                self.factory.side_effect = error()
                provider = self.module.LifeEngineMemoryProvider()
                with self.assertRaises(error):
                    provider.is_available()
                ctx = mock.Mock()
                ctx.register_memory_provider.side_effect = error()
                with self.assertRaises(error):
                    self.module.register(ctx)

    def test_installer_configuration_and_isolated_three_file_import_modes(self):
        profile = self.base / 'install profile'
        profile.mkdir()
        (profile / 'config.yaml').write_text('model: synthetic\n', encoding='utf-8')
        runtime = self.base / 'runtime'
        runtime.mkdir()
        store = self.base / 'install store'
        result = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', str(ROOT / 'tools/hermes_memory_install.py'),
                                 '--profile-home', str(profile), '--root', str(store),
                                 '--runtime', str(runtime), '--character-name', '合成角色', '--skip-verify'],
                                cwd=self.base, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['character'], '合成角色')
        copied = profile / 'plugins/life_engine'
        script = r'''
import importlib.util,json,os,pathlib,sys
directory=pathlib.Path(sys.argv[1]).resolve()
mode=sys.argv[2]
assert not any('xiangmu' in p.lower() for p in sys.path)
# 明确阻断真实 Host SDK；加载成功必须依赖插件自己的无 Host 替身。
sys.modules['agent']=None
name='isolated_package' if mode=='package' else 'isolated_standalone'
kwargs={'submodule_search_locations':[str(directory)]} if mode=='package' else {}
spec=importlib.util.spec_from_file_location(name,directory/'__init__.py',**kwargs)
module=importlib.util.module_from_spec(spec)
sys.modules[name]=module
spec.loader.exec_module(module)
service_module=sys.modules[module.RecallService.__module__]
assert pathlib.Path(service_module.__file__).resolve()==directory/'recall_service.py'
class Stub:
 def available(self):return True
 def recall(self,q):return []
 def render(self,r):return 'copied-package-only'
calls=[]
module.RecallService=lambda *a,**kw:(calls.append((a,kw)) or Stub())
provider=module.LifeEngineMemoryProvider()
assert not calls
assert provider.is_available() is True
assert provider.prefetch('q')=='copied-package-only'
settings=json.loads((directory/'settings.json').read_text(encoding='utf-8'))
assert list(calls[0][0])==[settings[k] for k in ('runtime_path','root','profile_home','character_name')]
assert provider.identity_signature()=={'life_engine_root':settings['root']}
print(json.dumps({'mode':mode,'imported_from_copy':True,'settings_used':True}))
'''
        for mode in ('package', 'standalone'):
            result = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', '-c', script,
                                     str(copied), mode], cwd=self.base, capture_output=True,
                                    text=True, encoding='utf-8', env=dict(ENV))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(result.stdout)['imported_from_copy'])


if __name__ == '__main__':
    unittest.main()
