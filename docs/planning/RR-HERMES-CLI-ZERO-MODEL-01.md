# RR-HERMES-CLI-ZERO-MODEL-01

当前能力与验收进度见 [STATUS](../STATUS.md)。前一切片的亲手核验方法见 [官方 MemoryManager 试用卡](../trials/RR-HERMES-OFFICIAL-MANAGER.md)。

## 目标

使用当前已观察的 Hermes 程序与同一隔离 Profile、store，沿正常 `hermes_cli.main` 入口进入 CLI 初始化，取得可辨认的输入就绪证据后受控退出。保持模型请求与请求尝试均为 0，保留业务记录及汇总游标。实际执行工具须先经独立审核。

## 已核源码依据

私有证据目录为 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01`，必要源码均按每文件 256 KiB 上限只读，保存摘要及有限函数行窗。

- `CLI-MAIN-STATIC.json` 与 `CLI-STARTUP-STATIC.jsonl` 绑定 `hermes_cli/main.py`，摘要 `e1321a2b30d92716b88c72fed3104b79195bc59067fad9f6b0740c3cc54f2f8c`。第 609 行支持直接保留指向具体 Profile 的 `HERMES_HOME`。本轮沿用精确隔离目录，避免重新解析用户默认 Profile。
- `CLI-BOUNDARY-STATIC.jsonl` 记录正常入口在参数分发前调用更新恢复与 bootstrap。`boot_bootstrap.needs_bootstrap` 根据安装身份和维护回执决定维护，当前取得的函数中没有显式禁用开关。
- `CLI-INITIALIZATION-STATIC.jsonl` 记录 `cli.py`，摘要 `872497bad8f6df02bc412d89e10028e2e9a610bd13066e2fdb5e0fa2f54a72f5`。构造函数委托初始化 mixin，交互循环在检查 stdin 前启动 spinner、process 和 wake 线程。
- 当前经典 CLI 使用 Gateway-backed agent。`safe-mode` 设置 `HERMES_IGNORE_RULES` 并跳过 memory，本轮回忆录验收保持该选项未启用。

## 执行前必须闭合的三个问题

1. 固定启动维护的读写落点。入口位于 `main.py` 第 28 行 early recovery、第 3463 行更新恢复及第 3468 行 bootstrap。必要函数为 `main_install_repair._recover_update_debts_on_startup` 第 188 行、`boot_bootstrap.needs_bootstrap` 第 134 行及 `run_boot_bootstrap` 第 218 行。先用定点只读元数据与回执观察判断官方流程是否自然无维护可执行，或核准官方禁用及隔离办法。生产目录、现有 Gateway 及现有进程保持受保护，不能用伪造维护回执达成启动。
2. 固定 Gateway 归属。入口指针为 `main.cmd_chat` 第 1684 行、`gateway_chat_startup.launch_gateway_chat` 第 33 行、`cli._build_cli_from_args` 第 1519 行与 `HermesCLI.__init__` 第 890 行。核明初始化是否懒连接，以及新 Profile 的本地端点、锁、会话库和认证落点。隔离新 Gateway 的合同应列出关闭调度、渠道、webhook、工具、MCP 与后台执行的官方配置及关闭方式，再审核执行范围。
3. 固定零模型的就绪与退出判据。入口指针为 `main._prepare_agent_startup` 第 2852 行、`_start_chat_background_prefetch` 第 1591 行与 `HermesCLI.run` 第 1409 行。确认模型校验、会话初始化和后台线程不会先行发起模型或网络调用。取得真实输入就绪事件后，仅发送 EOF 或正常退出键，检查所有本轮进程退出。单纯退出码或 EOF 本身不足以证明初始化已完成。

## 最小实施顺序

先仅定位上述三个问题所需的具名函数与官方参数，沿用已有配置与缺失输入适配证据。随后冻结入口参数、环境白名单、唯一测试目录、允许的局部 IPC、进程和时间预算，编写受守卫的正常模块入口工具，独立审核后执行一次。

新工具应保留所有既有拒绝与原件，使用独立 marker，失败即保存阶段、公共源位置和固定错误类别。恢复只能针对本轮隔离目标。异常退出时只处置本轮具名子进程。

分三步闭合执行合同。

1. 定点只读 preflight。核验当前入口、维护回执、待恢复标记和已有端点归属，保存固定元数据与布尔结论。未知字段先限定后续观察范围，不复制整树。
2. 新目标隔离 Gateway 回环。使用官方入口与明确的新本地端点，只完成无模型的健康或握手往返，核验进程、端点和数据路径均属于本轮隔离目标。具体 API 名称与关闭项由下一源码切片固定，执行前完成独立审核。
3. 正常 CLI 接入与退出。绑定已核验的隔离端点，走正常模块入口到输入就绪，然后受控退出并核对资源回收。生产 Gateway 的端点及进程应有明确排除证据。

## 验收与交付

要求正常入口身份及精确 Profile 得到核验，有真实输入就绪证据与正常退出回执，模型及发送尝试为 0，既有业务记录指纹和游标前后一致。工具、MCP、渠道、调度及更新维护的处理办法应有源码与实际证据对应。交付包含原始输出、固定源码清单、独立审核和新的 CLI 试用卡。

CLI 输入就绪与回忆注入分别验收。官方 loader、MemoryManager 的既有预取证据沿用原件，后续仍需验证正常 CLI 所属 Gateway 的 provider 注入路径。模型回答与自然度阶段应先闭合具体请求预算、重试计数和凭据使用范围。

## 启动维护范围附录

源码依据为私有 `BOOT-MAINTENANCE-ACTIONS-STATIC.jsonl`、`BOOT-HOME-STEPS-STATIC.json`、`BOOT-ADOPT-STATIC.json` 与 `BOOT-STEP-BOUNDARIES-STATIC.jsonl`。`BOOT_HOME_STEPS` 使用 `HOME_STEPS` 并排除 `sync_skills`，仍包含下表五个步骤。此附录只限定后续准备范围。

| 官方动作与指针 | 精确落点或条件 | 后续处理 |
|---|---|---|
| `boot_bootstrap.read_git_head` 第 30 行 | 官方解析实际 Git binary，执行 `git -C <HostRoot> rev-parse HEAD` | 另行固定只读子进程的 binary、argv、隔离环境与输出限制后审核，当前不执行 |
| `_RecordLock` 第 150 行与 `_write_record` 第 121 行 | 隔离 Home 根下 `installs/a02e489949921247/bootstrap/rr-recall-20261023-01.json`、同名 `.json.lock` 与 `.json.tmp` | 仅具名允许该隔离目录的正常锁与真实维护回执写入，保留失败原件 |
| `step_adopt_blessed_checkout` 第 177 行 | 候选 blessed 根为当前 Profile 下 `hermes-agent` 或 `/usr/local/lib/hermes-agent`；实际 Host 根均不同 | stamp 存在时更早走 `already-stamped`；stamp 缺失且根不匹配时走 `not-a-blessed-root`，Host 的 `install-stamp.json` 只涉及存在性检查，实际分支需元数据核验 |
| `step_migrate_config` 第 61 行 | 当前 Profile 的配置、配置备份及 `.env`，由实际版本决定是否迁移 | 准备合法的新 Profile 配置与备份；实际迁移及新增敏感输入访问须单列范围，不能伪造版本标记 |
| `step_state_db_guard` 第 137 行 | 当前 Profile 下 `state.db` | 元数据证明缺失时走官方跳过分支；存在时另审 SQLite 读取范围 |
| `step_drop_live_plugin_catalog` 第 163 行 | 当前 Profile 下 `cache/plugin-catalog.json` | 官方仅删除该缓存，允许范围限定在这一隔离路径；此步骤没有发起 catalog fetch |
| `expose_cli` 第 866 行 | `cli.expose_on_path=false` 在第 895 行触发官方 `config-disabled` | 在合法隔离配置中显式设置，跳过 launcher 发布及 PATH 曝露 |

推荐维持现有 `HERMES_HOME` 指向本轮固定 Profile，另将 `HOME` 放在本轮 BASE 下的 `os-home`，XDG 配置、缓存、数据及临时目录继续明确落在 BASE 内。单独隔离 `HOME` 仍不能覆盖 `expose_cli` 的所有写点，因为它还会尝试真实 Host 根的 `.hermes/bin`，应同时使用上述官方配置。

下一本地切片仅生成和验证 `memory.provider=life_engine`、`cli.expose_on_path=false` 的合法配置，设计对原 32 字节 `fb1f3695…` 配置的唯一备份和恢复方式。此配置不携带凭据及伪造版本。实际 Git 身份读取、BOOT 维护、缓存清理和配置写入应分别绑定最终工具与审核范围，网络、模型及 BASE 外写入继续拒绝。
