# RR-HERMES-USER-TRIAL-01 手动体验接入计划

本任务采用方案 C，使用现有 Hermes 程序与全新隔离 Home/Profile、Soul/store，先验证零模型安装载入，再准备用户手动体验。用户随后要求自行核查已运行入口并“尽快进行 hermes 测试”，同一隔离目标内必要修复按已有自主纠错授权串行推进，每个实际工具独立审核。用户已选 B 独立环境构建路线保留。当前能力与结果见[STATUS](../STATUS.md)。

## 可复用证据与必要缺项

### 本轮兼容修复任务与验收

用户要求尽快进行 Hermes 测试后，root 执行零模型真实 SDK 接口预检，证据在私有 `2026/11/09/rr-hermes-user-trial-01/SDK-PREFLIGHT-RESULT.json`，工具回执 `689fde`。原 39de 包与真实官方类身份一致，但实例 `name` 为 method，官方契约为 property，字符串相等检查 false。保留原候选及失败证据。原脚本执行前仅做方法层讨论，未完成逐脚本独审；它有写入、网络、子进程及固定凭据文件名拒绝门，没有完整导入读取白名单，后续工具须补齐再独审。

本片范围仅修正 provider 名称属性契约，新增对应回归测试，并保留既有配置拒绝与生命周期语义。验收要求相关测试真实通过、新冻结候选与源码差异可核、独立复审通过，随后真实 SDK 的类身份和名称契约通过。试用卡继续使用下方两会话合成场景。完整 CLI 自动分发、模型回答和自然度分别验收。未重新运行的测试保持未执行，不能以此预检推断已完成安装。

本次修复派生候选为私有 `2026/11/09/rr-hermes-user-trial-01/rr-property-candidate.zip`，SHA256 `d6cc57324d1e8fc801ce9d91da4befe323e7c208cdcc1fdefb6c5e391c5015c4`，manifest `bdae69bd18d5bb95b707d8c559abb1d85f326220db306d163157d8d260c8d980`。相对 39de 的 108 个内容成员仅 `integrations/hermes_memory/__init__.py` 增加 `@property`，源码 SHA256 `ccc183621f9e0f85003fc9d96e865c2884004b7ac55c178cbac9c882ab00b6c4`。测试任务依据用户本轮“好，尽快进行 hermes 测试”及已有自主修复要求推进此最小修复包，原 39de 保留原始结果。

root 定点检查发现 `/home/hechao/life-engine-rr-validation` 父目录也不存在，实际准备只允许新增这一个固定父目录，0700、UID1001，并保持下面 BASE 独占新建。读取为指定官方 SDK 源码、其必要 Python 源码依赖、解释器标准库及新 BASE。以 `-I -S -B` 避开 site 初始化及字节码写入，审计拒绝网络、子进程、敏感配置读取与 BASE 外写入。标准库需要的 `/proc/self/fd/<intfd>` 只用于验证本进程已开、属于 UID1001 的 BASE 内常规文件。Python 审计属于软件防护，独立的操作系统级沙箱尚未提供。

具体验证分为 setup、record、recall 三个独立进程，观察限时分别 45、20、20 秒，GNU timeout 加 2 秒退出宽限，外层再加 10 秒。任一失败立即停止，已存在的目标不清理或复用。工具与原始流置于同一私有目录，执行前核完整哈希与独审结果。流接纳上限为每流 16 KiB，在进程完成捕获后判定，超限或 stderr 非空保持 UNKNOWN。直接 SDK 生命周期验收须同时核类身份、字符串名称、2 轮次、1 回忆、游标 2、虚构语义、第三层文本及重启无重复。

官方 `agent.memory_provider.MemoryProvider` 经 `MemoryManager` 分发。历史文档记录 2026-10-19 真实 Hermes、真实模型的跨会话召回及两批写入观察。旧包证据支持接入路径可行，39de 真实加载仍待本次确认。整树源码快照、重新构建环境和 W1 角色卡中间件无需作为本 provider 试用的统一前置。[历史接入证据](../HERMES-MEMORY-PROVIDER.md)

最少缺项为隔离 Home/Profile 的真实解析、官方 provider 自动加载及无其他插件/工具/MCP/渠道/后台调度的启用集合。入口模块与解释器已按下方进程观察定位，独立 Profile 的可用启动命令仍须实际确认。若正常启动需要 bootstrap、下载或修复依赖，立即停止并报告具体缺项，另定修复范围。

## 阶段一拟批准范围，全程零模型

### 已观察的运行入口

2026-11-09 用户明确要求自行查找已运行的 WSL Hermes。root 通过系统 `/usr/bin/python3` 读取同 UID 进程的限长 cmdline、exe、cwd，并仅输出启动入口及白名单 Home/Profile 环境字段。工具回执 `4f9f84`、`dfb563`、`f72f17` 记录这次观察。Ubuntu 中 PID 512 的入口为 `/home/hechao/.hermes/tools/python-3.14.9+20261021-linux-x64/bin/python3 -m hermes_cli.main -p default`，其余参数已过滤；exe 实际解析至同目录 `python3.14`，Home 为 `/home/hechao/.hermes`。另有 PID 1212668 使用 `--profile momo gateway`，Home 为 `/home/hechao/.hermes/profiles/momo`；PID 1214513 为默认 Home 的 Gateway。进程快照会过时，执行前须重核身份。

入口模块和解释器已观察，完整可复现启动参数、隔离配置和 provider 加载仍需核实。此次没有启动 Hermes、导入其模块、安装插件或发起模型请求。当前 Shell PATH 中未解析到 `hermes`，不据此推断 Hermes 未运行。后续使用已观察的绝对解释器及模块入口准备，避免依赖 Shell 别名。

以下为规划对象。实际入口、最小加载读写范围、时间与进程预算补齐并通过工具独审后，再形成具体执行批准范围。

唯一新基目录为 `/home/hechao/life-engine-rr-validation/rr-20261023-01`。先核不存在、用户身份及父链无越界链接，存在即停，保留对象。目标固定为下表。

| 对象 | 基目录下的路径 |
|---|---|
| 独立 Home | `hermes-home` |
| 新 Profile | `hermes-home/profiles/rr-recall-20261023-01` |
| 独立 Soul/store | `soul-store` |
| 冻结包与 runtime | `packages/<完整包SHA>/package` |
| 脱敏回执 | `evidence` |

原候选包为 `C:/Users/hechao/.codex/visualizations/2026/10/23/rr-unicode-package-smoke-01/rr-local-candidate.zip`，SHA256 为 `39de97b51568d6fe393b1436f9af42fa3f424a3cfe0dcb1581e5b3866420a753`，manifest 为 `35c6717c8d6c96c0231eaa7284887f0aeb4e5c85e40d9d99c02be45a4d11fb1d`。本轮本地核得原包 348334 字节及完整 SHA；实际测试对象采用上文属性修复后的派生包 d6cc。[候选对齐](../trials/RR-CANDIDATE-ALIGN.md)

拟批准一次有终点的零模型预检与接入准备，确认当前入口和必要依赖、Home/Profile/日志/会话/任务实际落点，核包成员安全及清单后仅向新目标安装 provider。安装器必须显式指定新 `--profile-home`、`--root` 和包内 `--runtime`，核副本哈希及官方 provider 实际载入，再交付用户可用的启动 argv。写入限定新配置、插件、安装备份、冻结包、测试数据库/游标及日志。runtime 必须保留。已有 `memory` 配置冲突即停。

`available()` 会初始化或迁移指定 store，因此拒绝既有 store，不能使用默认 `~/.life-engine-hermes`。只换 Profile 仍可能共享 Soul。不得复制旧角色、共享数据或 `.env`。批准范围内正常凭据解析沿原合同与前置门，新增解析对象需单列。系统启动会加载标准库、必要依赖及配置，并可能写日志/会话，必须确认落点。上述零模型边界应先通过本地工具核对与独立审核，不能直接以此文执行未知启动流程。

原 027219 合同的隔离边界与前置门继续作为参考；旧批准不能覆盖本次 39de 和 C 启动范围，须另行明确。既有 Profile、生产数据及 Gateway 均受保护，禁止新依赖安装、下载、渠道发送和定时任务。[原体验合同](RR-HOST-EXPERIENCE-01.md)

## 阶段二手动试用卡

模型体验沿原至多三会话、五次实际 API 的有界门准备，包含 retry、fallback、辅助请求及工具轮。必须能在调用前统一预扣，数聊天轮次不足以证明上限。阶段一成功后单列所需新增范围，门不足则保持模型请求零次。

1. 用户先看零模型回执，核对包 SHA、Profile/store/runtime 和实际启用插件。提供已核启动命令后，一次只打开该 Profile 的一个进程。
2. 合成扮演中说“我把铜钥匙藏在白塔第三层”，完成一轮后正常结束会话，观察轮次记录、会话汇总和游标。
3. 新会话追问“那次扮演中铜钥匙放在哪里？”，预算允许时再问未提供细节与无关问题。分别记录实际注入、回答的扮演边界与用户自然度感受。回答不能替代存储证据。
4. 结束本次进程。仅在新 Profile 内按备份及安装哈希恢复 provider 配置，保留目录与脱敏证据。未触发汇总则报告钩子缺口，手动 flush 另按固定工具确认参数准备，禁止重置游标凑结果。

初版编写时仅有本地方案，尚未运行 Host、模型、安装、dry-run 或测试。后续操作与证据指针见[续接记录](RR-AUTONOMOUS-HANDOFF.md)，当前各层验收结果只见[STATUS](../STATUS.md)。加载、记录、汇总、跨会话注入及自然度按各自实际证据判断。
