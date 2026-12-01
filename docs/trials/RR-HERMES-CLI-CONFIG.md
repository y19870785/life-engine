# 隔离 CLI 配置准备试用卡

当前能力与执行进度见 [STATUS](../STATUS.md)，用途见 [CLI 启动维护范围](../planning/RR-HERMES-CLI-ZERO-MODEL-01.md)。

## 怎样亲手验

打开私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01` 中的 `cli-isolated-candidate.yaml`，核对以下 62 字节配置。

```yaml
memory:
  provider: life_engine

cli:
  expose_on_path: false
```

文件 SHA256 为 `3500021e24e2535b4a1e2eb3f283b4c59659145408c703314b8c9fb9947c86e1`。原输入限定为 32 字节、摘要 `fb1f3695da2f1dffb1341f837452b6d7b0d3719bc609580e609c380322ce48d9`。其他输入应由生成器明确拒绝，测试方法见 `test_prepare_isolated_cli_config.py`。

## 能观察到什么

候选保留 `life_engine` provider，并显式使用 Hermes 官方 `cli.expose_on_path=false` 跳过 launcher 发布。候选没有版本标记或凭据。生成清单为 `CLI-CONFIG-GENERATOR-MANIFEST.json`，备份和恢复设计见 `CLI-CONFIG-TASK.md`。

## 证据边界

具名单次配置 stage 使用私有 `run_cli_config_stage_v2.py`，源码清单为 `CLI-CONFIG-STAGE-V2-MANIFEST.json`，结果及 marker 前缀为 `CLI-CONFIG-STAGE-V2-ACTUAL`。执行前须核独审件和未消费 marker，已有 marker 时先收取原件。

该 stage 先核旧配置与既有备份，再建立独占锁、新的 32 字节备份及 62 字节暂存文件，逐步同步并重核后原子替换。随后调用官方 `load_config()` 核验 provider 与关闭 PATH 曝露的设置，保存新文件身份及实际摘要。解析器改变配置或任何阶段失败时保留证据，恢复操作须另核候选与备份。

此过程限定本轮隔离 Profile 没有并行 writer。独占锁与替换前复核可拒绝已检测的并发变化，标准库 `os.replace` 本身没有原子 compare-and-swap 语义。

这里交付本地字节生成与输入拒绝测试。Host 备份、配置写入和官方解析应分别核对之后具名单次执行的原件。生成器使用独占输出，已有候选时先收取产物。后续写入前仍需复核实际配置身份和字节，使用唯一备份，恢复时同时核验候选及备份。

## 独立 Gateway 配置核验

`gateway-standalone-candidate.yaml` 在上述配置后追加官方配置项。

```yaml
gateway:
  standalone: true
```

新候选为91字节，SHA256 `989b465c078a4401afc4ed10316ade409b403c50677e7d6e0e0afef446477cea`。源码清单为 `GATEWAY-STANDALONE-CONFIG-MANIFEST.json`，单次入口 `run_gateway_standalone_config.py`，原件前缀 `GATEWAY-STANDALONE-CONFIG-ACTUAL`。先核独审和当前 marker，已有 marker 时收取结果。

检查实际回执中的 `standalone_verified`。这个值要求官方 `profile_is_standalone` 返回 true，并要求两个 multiplexer 目标派生函数均返回 None。检查当前62字节配置的完整唯一备份、写入后91字节摘要、官方 provider 与 PATH 设置解析结果。失败时保留真实配置摘要及恢复材料。

配置解析只能证明启动目标选择。真实 Gateway 端点归属、正常 CLI 会话输入就绪、空渠道与 MCP 集合、零模型请求和正常退出，须继续检查独立闭环原件。
