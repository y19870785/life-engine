# Life Engine 作为库使用

本文件说明"别人如何复用 Life Engine"。当前状态：**可安装、有稳定导入面**，
运行时仍需要先创建安装实例（onboarding），且宿主适配器尚未完全外迁。

## 安装

要求 Python 3.11+，零第三方运行时依赖。

```bash
pip install -e .
```

仓库根目录的 `setup.py` **不是** pip 安装入口，而是部署/onboarding CLI：

```bash
python setup.py        # 创建安装实例、初始化数据目录
```

## 稳定导入面

只有 `life_engine/__init__.py` 里导出的名字算公共 API：

| 名字 | 说明 |
|---|---|
| `__version__` | 版本号 |
| `defaults(agent_id, name)` | 默认配置字典 |
| `load(home, agent_id)` | 读取已有配置 |
| `MemoryRuntime(repository)` | 记忆运行时（需要仓储） |
| `StoryRuntime(...)` | 故事/事件运行时 |
| `LivingRuntime(...)` | 生活/主动判断运行时 |
| `DomainError` | 领域错误基类 |

其余模块（`*_schema`、`*_codec`、`hermes_*`、`cli` 等）视为内部实现，
版本升级时可能调整，不建议直接依赖。

```python
import life_engine

print(life_engine.__version__)
config = life_engine.defaults('assistant')
```

## 关于运行时装配

`MemoryRuntime` 需要一个 `SQLiteMemoryRepository`，而仓储只接受
**已登记安装**（由 `setup.py` 的 onboarding 创建，含 generation 与 registry）。
因此最小示例不会 `import` 就能起一个内存库；这是刻意的安全设计，不是漏掉的工厂函数。

完整装配顺序见 `runtime/life_engine/deploy_cli.py`；如果要做自己的宿主，
复制 onboarding 的步骤，或等后续版本提供 `bootstrap(home)` 公共入口。

## 宿主适配器（当前限制）

包内仍有 7 个 `hermes_*` 模块（`hermes_card_hook`、`hermes_card_import`、
`hermes_profile_setup` 等）。它们**不会被 `import life_engine` 加载**
（懒导出），但物理上仍在包内。

下一步计划：把这些模块迁到 `integrations/` 下的宿主适配器目录，
让核心包不含宿主专属代码。在那之前，非 Hermes 宿主可以只使用
`MemoryRuntime` / `StoryRuntime` / `LivingRuntime`，不 import 这些模块。

## 不承诺稳定

- SQLite 表结构（`DATA_SCHEMA = 8` 冻结，升级需单独评审与迁移）；
- 内部模块路径与文件布局；
- 事件/记忆的具体字段顺序（以 schema 与测试为准）。

## 示例

- `examples/minimal_host.py`：导入公共 API、打印版本与默认配置键。
