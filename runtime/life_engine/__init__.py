"""Life Engine 公共 API。

只在这里承诺稳定的导入面；其余模块视为内部实现，可随版本调整。
运行时需要"已安装实例"（由 ``setup.py`` 的 onboarding 流程创建），
因此本包不提供直接可用的内存仓储；见 ``docs/LIBRARY.md``。
"""
import importlib

__version__ = "0.3.0"

_EXPORTS = {
    'MemoryRuntime': ('.memory_runtime', 'MemoryRuntime'),
    'StoryRuntime': ('.story_runtime', 'StoryRuntime'),
    'LivingRuntime': ('.living_runtime', 'LivingRuntime'),
    'defaults': ('.config', 'defaults'),
    'load': ('.config', 'load'),
    'DomainError': ('.domain', 'DomainError'),
}

__all__ = ['__version__', *sorted(_EXPORTS)]


def __getattr__(name):
    if name not in _EXPORTS:
        raise AttributeError(name)
    module_name, attribute = _EXPORTS[name]
    module = importlib.import_module(module_name, __name__)
    value = getattr(module, attribute)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()) | set(__all__))
