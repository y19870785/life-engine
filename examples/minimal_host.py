"""最小宿主示例：只使用 Life Engine 的稳定导入面，不需要安装实例。

运行：
    python examples/minimal_host.py

它证明三件事：
1. `import life_engine` 不需要第三方依赖，也不会加载 Hermes 适配器；
2. 三个运行时类都可用公共 API 导入；
3. 默认配置可以直接拿到。
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'runtime')]
import life_engine


def main():
    print('version:', life_engine.__version__)
    config = life_engine.defaults('assistant')
    print('config keys:', ', '.join(sorted(config)))
    print('agent_id:', config.get('agent_id'))
    for name in ('MemoryRuntime', 'StoryRuntime', 'LivingRuntime'):
        print(name, 'available:', getattr(life_engine, name).__name__)


if __name__ == '__main__':
    main()
