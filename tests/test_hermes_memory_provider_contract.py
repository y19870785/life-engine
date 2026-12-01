"""以官方 SDK 的属性形状核对 provider 名称。"""
from abc import ABC, abstractmethod
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest import mock


class OfficialShape(ABC):
    @property
    @abstractmethod
    def name(self):
        raise NotImplementedError


class ProviderContractTests(unittest.TestCase):
    def test_name_is_string_property_with_official_sdk_shape(self):
        source = Path(__file__).resolve().parents[1] / 'integrations/hermes_memory/__init__.py'
        module_name = '_rr_official_property_contract'
        sdk = types.ModuleType('agent.memory_provider')
        sdk.MemoryProvider = OfficialShape
        spec = importlib.util.spec_from_file_location(
            module_name, source, submodule_search_locations=[str(source.parent)])
        module = importlib.util.module_from_spec(spec)
        replacements = {'agent': types.ModuleType('agent'), 'agent.memory_provider': sdk,
                        module_name: module}
        with mock.patch.dict(sys.modules, replacements):
            try:
                spec.loader.exec_module(module)
                provider = module.LifeEngineMemoryProvider(service=object())
                self.assertIs(module.MemoryProvider, OfficialShape)
                self.assertIsInstance(provider, OfficialShape)
                self.assertIsInstance(type(provider).name, property)
                self.assertIs(type(provider.name), str)
                self.assertEqual(provider.name, 'life_engine')
            finally:
                for name in list(sys.modules):
                    if name.startswith(module_name + '.'):
                        sys.modules.pop(name, None)


if __name__ == '__main__':
    unittest.main()
