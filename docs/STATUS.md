# STATUS — 单一状态源

更新：2026-12-02。**本文件是当前状态的唯一真相源。**
其他文档请链接到本文件，不要再复制状态块。

## 一句话

当前主线是**角色扮演回忆录**：扮演结束后 Soul 仍记得那段经历，并明确知道那是扮演。
本地 Core 已实现、有测试、可亲手试用；**V59版本完整零模型启动链已实际通过：CLI输入/正常quit、Gateway自然退出及业务后验均通过；当前SDK源码变更后兼容核验中，模型聊天仍待验收**。
历史安装版本的证据单列如下，不能覆盖本轮代码。

## 三条线

| 线 | 状态 | 说明 | 入口 |
|---|---|---|---|
| 角色扮演回忆录 | `IMPLEMENTED_LOCAL / EXPERIENCE_NOT_PROVEN` | 本轮列明的本地切片已验收；同义、恢复及真实体验边界见下文 | [ROLEPLAY-RECALL](ROLEPLAY-RECALL.md) |
| Hermes 记忆 provider | 历史 `INSTALLED_AND_VERIFIED`，`ZERO_MODEL_NORMAL_RUNTIME_VERIFIED_V59 / CURRENT_SDK_NOT_PROVEN / MODEL_CHAT_NOT_PROVEN` | 隔离候选持久化、官方加载和Manager预取已证；V59完整正常链验收保留，当前SDK差异须核验后再进入模型门 | [HERMES-MEMORY-PROVIDER](HERMES-MEMORY-PROVIDER.md) |
| 角色卡导入 / Hermes 真机（W1） | `BLOCKED` | `T1_FAILED / HOST_DEPENDENCY_GAP`；卡在 Hermes 自身 bootstrap 准备 uv venv 被测试工具拒绝 | [W1 验证记录](validation/W1-HERMES-TEXT-BASELINE.md) |
| Soul Continuity M1 写入路径 | `PARKED` | M1-A 探针 `E0_SYNTHETIC_PARTIAL`；同身份直写绕过与整体回滚问题在单机部署下原理性难以满足 | [M1-A 证据](planning/M1-A-PRIMITIVE-ADMISSION-EVIDENCE.md) |

## 不变常量

```
__version__        = 0.3.0
DATA_SCHEMA        = 8
Signature          = SP-005A-living-runtime-v1
TEMPLATE_VERSION   = SP-004K-prompt-v1
REAL_SEND          = NO
ACK_VALIDATOR      = HOST_GAP
```

## 门禁

| 门 | 状态 |
|---|---|
| 角色扮演回忆录（Core 本地） | 开放，有试用卡 |
| Hermes 记忆注入（`dongxue`） | 历史安装版本已用真实模型验证；本轮补丁未部署 |
| 真实发送 / 渠道 | 关闭 |
| 真实 Host 插件加载（角色卡线） | 关闭（W1 未通过） |
| Schema / 迁移 | 关闭 |
| M1 写入路径 | 暂停 |

## 测试

正式解释器 Python 3.11+。最近一次全量（Python 3.12，Windows）：

```
py -3.12 -B -m unittest discover -s tests -q
```

2026-11-09 本轮全量实际运行结果为 `OK (skipped=4)`、退出码 `0`，原始流与终态见私有 `2026/11/09/rr-hermes-user-trial-01/FULL.*`。原 stderr 含子进程 readerthread 解码异常与临时目录警告，原件保持。已定位隔离测试子进程缺少显式 `-X utf8`，补充该参数和中文 JSON 输出断言后，配置模块真实通过且无该解码异常，见 `UTF8-RED.*`、`UTF8-GREEN.*`。修后测试全集未重跑；独审结合产品字节不变及这项定向回归批准本轮零模型执行门。新候选 83 个产品 Python 文件均与工作树一致，未提交。

此前 2026-10-24 RR-RETRIEVAL-UNICODE-01实际运行结果：`OK (skipped=4)`，退出码 `0`。
测试前后187份源文件/fixture清单一致，收取终态时当前hash也匹配；原始日志与终态回执
保存在私有验收目录 `rr-retrieval-unicode-01/ROOT-FULL.*`，stderr SHA
`95a7283758b84adf4932c6a1365ce7817941279e0ab61af63b4a9ace89a78799`。
其中一项跳过来自本机真实symlink创建权限不足，不将reparse替身测试升级为真实链接验收。
此前写门与查询完整性切片全量亦通过，独立原件保留在各自验收目录。
运行中有临时目录 `ResourceWarning`；没有把警告隐藏或改成通过条件。

测试数量以实际运行输出为准，**不在文档里写死数字**（历史数字会过期）。

手动汇总切片（2026-10-20）：`tools/hermes_memory_flush.py` 已有本地合成测试、
独立代码审核及跨进程试用证据。默认登记候选，显式 `--accept` 才请求接受；
已有候选可用新管理入口逐条查看元数据并显式接受，重复请求复用原接受回执；
试用见[候选管理卡](trials/RR-RECALL-ACCEPT.md)。没有新增真实 Host、模型或发送验收。
汇总入口仍见[手动 flush 试用卡](trials/HERMES-MEMORY-FLUSH.md)。

## 下一步

2026-12-02 V77、V78、V82静态采集及实际独审已通过。当前Linux启动时间改由 `_subprocess_compat` 读取，`spawn-ledger.json` 位置优先安装machine-root且坏账本路径可改名，完整启动仍需验证隔离根。V80新版FD总数与原子写入两个兼容候选已通过本地测试和独审，未嵌入启动器。V85已实读具名安装事实，登记环境为 `4c7ff63bf726477998b006e989c9b893`，解释器指向管理的Python 3.14，实际独审待收；该观察未启动隔离环境。下一核原启动守卫绑定的11个具名依赖，再按当前身份组装并验证启动/退出。

V81接入真实安装的候选HTTP/1编码器和临时账本，仅发送目标为内存替身，独审 `B-HTTP-HEADERS-V81-ACTUAL-CHECK.json`（88a05e1c…）已通过。同一账本观察到同步1次、异步4次均先扣额，第6次拒绝。V84请求体的本地仅文本、同模型、无工具条件及可撤授权已独审通过（6f06c363…），须进一步验证实际客户端绑定及真实传输覆盖。真实默认Profile配置与凭据未读，模型调用0。

V85安装事实实证已独审（359248f0…）。V86对当前登记环境的11个旧启动依赖完成单次盘点，`PARTIAL_UNKNOWN`/exit2，stdout3359B、stderr0，SHA256 `bea10b7c381c8cdba36875013c61298ce16b108d13b517f3b241cee767601a16`，实际独审 `5e323b24…` 已核实。6项与V59摘要相同，4项变化（charset_normalizer两个扩展、prompt_toolkit入口、pydantic_core扩展），1项旧watchfiles扩展路径缺失。变更的三个原生扩展还观察到组可写权限。下一定位缺失扩展、复核变化的程序与原生边界，并组合启动候选回归。实际解释器尚未用于正常Hermes启动。

2026-12-01 恢复原隔离 Hermes 独审。V65 三个客户端程序已通过执行前双门并完成唯一静态采集，exit0、stdout32542B、stderr0、原流完整，SHA256 `f2a989eca4b8104ec296fd28d77116181072a34b47183e3f40de3e6884af42ad`，实际独审 `B-MODEL-SOURCE-V65-ACTUAL-CHECK.json`（aa86c4c7…）通过。源码确认 OpenAI 兼容分支使用 HTTPX，具名请求构造禁用 SDK 内置重试，但 Hermes 外层仍负责重试、轮换与 fallback，且存在共享传输和特定端点的压缩重放客户端。实际默认路由、底层请求覆盖及当前启动仍待验收。模型请求0，真实默认配置与凭据未读取。

V66 五个配置读取相关程序与 V67 八个启动相关程序分别完成静态采集和独审。`read_raw_config_readonly` 负责原始配置，共享进程内缓存，最终默认模型仍受托管配置、环境及后端选择影响。V67 确认当前 `_kanban_busy` 的只读 SQLite URI 形态保留，但 `busy_reason` 的诊断帧改变，旧启动守卫不能只换摘要。V68 静态程序采集确认 `utils/__init__.py` 将原子写入口转发到 `utils.files`，状态库的新入口和写入实现继续核验。

V69在双门后实读固定WSL根的默认选择标记及目录元数据，观察到候选 `momo`，实际独审 `B-MODEL-PROFILE-SELECTOR-V69-ACTUAL-CHECK.json`（19caba55…）通过。此候选来自 `/home/hechao/.hermes` 的选择标记，其他启动环境覆盖待核，尚未读 Profile 配置或凭据，模型调用0。下一步并行审核具名的托管配置、请求发送与启动写入相关程序，同一隔离目标及3/5原预算保持。

V70旧venv首个HTTPX路径缺失并拒绝，V73已定位另外两个候选环境，活动解释器仍需绑定。V74对两候选逐个确认同文件身份并独审取得六份共用传输源码，确认须在同步/异步HTTP1/2请求头函数原调用前持久预扣，HTTP2须早于编码进共享缓冲。V76首次独审发现异步子任务复制上下文后可以在轮次结束后触发发送。修复为共享授权撤销并拒绝不同线程后，旧反例转通过，真实临时账本加发送替身的三项测试与最终本地独审 `B-V76-HEADER-BUDGET-CHECK.json`（056daf2b…）通过。仍须验证实际运行类、请求体模型与旁路覆盖。V71托管配置及V72状态分发源码均独审通过，已定位新版状态库和文件写入入口，完整正常启动尚待兼容修复与实证。模型请求0、实际预算账本未初始化。

2026-11-29 继续原隔离模型接入，默认模型来源已由用户明确为 **Hermes 当前默认 Profile**，不再重复询问来源。V59完整零模型启动、真实输入及正常退出的历史验收保留，不重放其执行标记；当前SDK发现源码漂移，因此该历史验收不能自动证明当前全部SDK字节或模型链就绪。当前真实模型请求0、默认Profile配置与凭据未读、实际模型预算账本未初始化，原最多3会话/5实际API及REAL_SEND=NO保持。

最新盘点：V62遇已具名程序缺失，exit1/原流0+334B，未发布当前摘要；独审 `B-SDK-INVENTORY-V62-ACTUAL-CHECK.json`（36fa6f9a…）闭合。V64新增缺失负面帧后，5项当前局部测试及独审双门通过，唯一实际exit2/`PARTIAL_UNKNOWN`、原流16265B+0完整，SHA256 `5f509e673149939e0d0ffc5469e7c3206d30d0847633ad1b48931dcf840cb13d`。52条中48条取得摘要（14同历史、34变化），4个旧路径缺失：`hermes_state_lockguard.py`、`hermes_state_readpool.py`、`hermes_state_wal.py`、`utils.py`；读取程序共2595369B。该结果只描述具名旧路径，不证明当前安装损坏、更新原因、全SDK或原子快照，也不授予执行许可。实际证据独审 `B-SDK-INVENTORY-V64-ACTUAL-CHECK.json`（e1db2a86…）已通过事实核验；V63当前配置/selector六文件静态采集已完成，详情见下段。后续先审当前正常路由，再审真实发送与当前启动绑定；不将旧调用链升级为当前就绪。以下V62“准备”等描述保留为该次执行前记录，当前以本段为准。

新增本地能力：V60路由摘要对象的直接构造校验已修复并通过独审 `B-V60-ROUTE-BINDING-CHECK.json`（d1690d76…）；V61独占诊断子进程在输出白名单结果后直接退出，16项同源合成子进程测试及独审 `B-V61-PRIVATE-CHECK.json`（adae52d7…）通过。该能力防止被测SDK调用的延后日志随普通退出泄露，仅限独占子进程，尚未接入真实凭据预检，不能称通用CLI隐私过滤或已完成实际HTTP预算门。

V63当前六程序静态采集已在双门独审后唯一执行：exit0/42899B stdout（SHA256 `e179848902c875d53fd6d63485cc0d7d596bc3eab788c25bb41dd49f791cc45a`）、stderr0、无截断，实际独审 `B-MODEL-SOURCE-V63-ACTUAL-CHECK.json`（5cbac564…）已通过。当前config `load_config_readonly` 仍经ensure_home和备份，runtime_provider仍含recover_for_provider及codex_app_server覆盖分支，不可直接当无副作用凭据预检或默认HTTP路径执行。所选方法已含装饰器与词法类归属，缺名函数和未采依赖不冒充闭包。下一V65三程序客户端静态审阅束已准备，尚未执行；仍未读取真实默认配置或凭据。当前额度primary95%/weekly15%/allowedtrue，已保存操作断点，没有把临近额度写为实际限额错误。

ROUTE09–12程序静态采集已闭合并独审；ROUTE13–15部分失败原件保留。已定位真实调用链包含Gateway prompt.submit、AIAgent及预览/辅助旁路，逻辑提交计数不足以保证API上限。普通配置读取也可能先引导.env/managed.env并选择插件后端，不可按函数名认定无副作用。ROUTE14实际在旧config_backend摘要门拒绝；ROUTE15取得当前backend 27932B/SHA256 `4ac1e737a3773c1cc381585da264dff5ca66cd3c1b6223ea8351f4c0ce75570f`，随后在profiles旧摘要门拒绝，均已退出且无在途会话。V62正准备对52个此前具名SDK程序做有界摘要盘点，独审前不执行；不采配置、凭据、World数据，不修改SDK或旧pin。剩余步骤仍为当前源码兼容核验、正常默认路由/凭据预检、底层每次API预扣覆盖与独审、原预算内实际模型及手工聊天入口验收。查验见[模型门卡](trials/RR-HERMES-MODEL-GATE.md)，精确操作指针见[交接](planning/RR-AUTONOMOUS-HANDOFF.md)。下列日期记录保留为历史证据，不覆盖本段。

2026-11-10 本轮隔离候选已通过真实官方 `load_config → find_provider_dir → load_memory_provider → MemoryManager` 初始化、预取与关闭链，并通过独立实际证据审核。RP 轮次 2、Soul 记录 1、canonical 回忆 1、游标 2，业务前后指纹一致；预取上下文 409 字节，SHA256 `eafa98dabeb85c3fec12149a9395019f64ad17cf8662ec8af1d80c0b57767f26`，包含第三层及扮演边界。配置前后仍为 32 字节、摘要 `fb1f3695…`。原始流见私有 `MISSING-DOTENV-V2-LOADER-ACTUAL.*`，实际独审 CHECK `e3375687` / REVIEW `b5167234`。

本次测试在守卫下具名初始化固定标准库 `ctypes`、使用官方 `HERMES_SKIP_CHMOD=1`，并对新 Profile 中两个实际不存在的可选环境文件保留 `ENOENT` 语义，内容读取为 0。允许既定 Core 运行元数据写，业务追加、flush、额外 probe 与模型请求均为 0。可选 `jiter` 导入及早期 HOME 路径拒绝仍保留，整体 ABI 就绪尚未证明。CLI 正常入口、模型回答和用户体验是后续验收项。手工复核见[官方Manager试用卡](trials/RR-HERMES-OFFICIAL-MANAGER.md)，下一步见[CLI零模型合同](planning/RR-HERMES-CLI-ZERO-MODEL-01.md)。

CLI 启动维护定点预检已实际采集七类目标的元数据。该次快照的中断 pull、ZIP 交换、暂停及退休记录均缺失，单层 claim 枚举完整且为 0，`recovery_no_pending=true`。新隔离 Profile 的 bootstrap 回执祖先尚不存在，安装 identity 未观察，bootstrap 保持 `UNKNOWN`。本次没有文件内容读取、Hermes 导入或模型请求。原件见私有 `MAINTENANCE-PREFLIGHT-ACTUAL.*`，实际独审 CHECK `17b383d5` / REVIEW `0a4ff4dd` 已通过。无 pending 是该次快照结论；复核方法见[维护预检卡](trials/RR-HERMES-CLI-MAINTENANCE.md)。

隔离 CLI 配置前三次实际更新的历史证据如下。前两次设置memory.provider、cli.expose_on_path和gateway.standalone，保留各自原始回执与备份。第三次V53在持有原Gateway flock的静止目标内，统一设置 `model_catalog.enabled=false`、`gateway.unmanaged_idle_exit_seconds=10`、`agent.disabled_toolsets=[all]`；官方解析及catalog get/refresh禁用返回均通过。V53当时配置197字节，SHA256 `9d81233cd034c17bc775069dd93a5104ccf6510ec3c41d7e3a41181341a2aa7c`、inode731298、mtime_ns1795227879470039757、UID1001/0600。原91字节配置已独占备份为config.yaml.rr-startup-v53-backup-20261121，config锁释放、Gateway锁FD关闭、目录fsync均有回执。实际0.640秒/exit0，模型和probe0，缺失环境检查2次/内容0；8项原policy拒绝保留，不称全程无拒绝。原件为私有 `STARTUP-CONFIG-V53-ACTUAL.*`、`V53-CONFIG-EXECUTOR-RECEIPT.json`；实际独审SHA `56ce7c93bc2a4c461e94b1362125613daac20eb4194fbd76216c6b58ebf13fc8`通过。工具只保证静止目标及替换前复核，不声称任意外部写入的原子CAS；本片未重采业务指纹，实际工具集合仍 `NOT_PROVEN`。新运行器须按此实际新身份精确重绑，旧91字节入口不再可用。查验见[配置卡](trials/RR-HERMES-STARTUP-CONFIG.md)。

Git 安装 identity 已实际观察成功，提交 OID 为 `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19`，固定 Git 调用 1 次、子进程关闭完成、模型请求 0。工具已移除无关 BOOT 源码读取前置，并修复普通 Git 配置兼容，原危险扩展拒绝回归通过。原件见私有 `GIT-IDENTITY-V4-ACTUAL.*`，实际独审 CHECK `91e028c4` / REVIEW `0096ebfa` 已通过。此 OID 表示官方安装身份，Host 工作树与该提交一致性及 native OS 强隔离尚未证明。后续按[BOOT配置分支计划](planning/RR-HERMES-BOOT-CONFIG-BRANCH-01.md)准备本轮隔离启动维护。

隔离 BOOT 已通过真实执行。首次运行的 `state_db_guard` 被 psutil 扩展载入守卫拦截，失败回执已完整保存为独立备份。恢复先完成固定 psutil 扩展的 150904 字节 fresh 摘要核验及真实初始化，再由官方函数执行五个维护步骤，全部返回成功并生成可核验回执。配置前后为 `3500021e…`，恢复过程真实 Git 调用 1 次并关闭，模型请求 0。原件见私有 `BOOT-PSUTIL-RECOVERY-V2-ACTUAL.*`，本次实际独审 CHECK `1f6952f3` / REVIEW `d12777e9` 已通过。此验收支持当前隔离 Profile 的正常启动维护，后续进入 Gateway 与 CLI 输入就绪验证。

V50 已经独审及唯一真实运行：欢迎界面五种固定本地只读 Git 查询全部退出0、未超时超限、所属Git子进程清理完成，describe/session各一个ACK。该整条Git兼容问题已走通。主链仍为 `UNKNOWN / OWN_CHILDREN_CLEANUP_FAILED / CLI_MODEL_NOT_PROVEN`：CLI总输出70057字节触及原65536上限，清理记录 `CLI_STREAM_INCOMPLETE`，CLI被清理为-9、Gateway为1；只留持久锁。输入就绪、受控 `/quit`、正常退出、完整worker及业务after尚未取得。双方最新checkpoint各有三次未归因outbound拒绝，模型尝试字段各为0但联合终态未证。欢迎与Goodbye文字不能替代原就绪/退出门，界面列18工具也不能冒充空工具集。原件为私有 `GATEWAY-CLI-RUNTIME-V50-ACTUAL.*`、`V50-RESTORE-EXECUTOR-RECEIPT.json`；独立实证审核 `B-V50-RESTORE-ACTUAL-CHECK.json` SHA `73206e8cdd132c6e047894e5608543d007dad34f9e59820c4c8d3d92fc072567`。下一处理自有重复全状态诊断体积并补公开祖先来源，按[启动链查验卡](trials/RR-HERMES-STARTUP-DIAGNOSTICS.md)复核，原上限与安全拒绝保持。测试握手120秒、CLI180秒、外层600秒；官方默认10秒体验及OS强隔离未证明。V50当时可复用的完整业务前后指纹证据为V23，后续独立验证见下文。

V51 稀疏诊断已实际解决前轮输出超限：177.560秒退出2，控制器stdout31268字节、stderr0，无截断，所属进程清理 `COMPLETE`、CLI退出2、Gateway清理1。CLI partial报告取得，但正常输入与 `/quit`、Gateway完整报告和业务after未验收。输入链实际拒绝为 `SIDE_EFFECT_DENIED`，定位 `prompt_toolkit._restore_sigint_from_ctypes` 的SIGINT C API。CLI最终部分计数 outbound5/model尝试2/submit0/tool0，两次测试端点尝试均被拒；最新来源为模型选择器预热的 `models.fetch_api_models`，不是模型回答成功或真实API发送证明，旧OTHER三次仍待独立定位。缺失环境检查为256missing/content_reads0，另219次超预算拒绝，不等于219次内容读取。实证独审 `B-V51-RESTORE-ACTUAL-CHECK.json` SHA `9d68ea6dd9ab7a32d73b9efbd162def1a7924e289d3870f6a3743398ae1beea9`。下一按[输入与退出查验卡](trials/RR-HERMES-INPUT-COMPLETION.md)保持原信号恢复、明确停用测试进程可选预热并补最初拒绝来源；模型测试与空工具集仍未就绪。

V52已取得真实输入render与input-ready、受控 `/quit`、CLI清理前及最终退出0，CLI完整部分报告的model/outbound/submit/tool均0；SIGINT符号2/get1/set1/restored=true，optional picker跳过1次，缺失环境24次/denials0/content0。原始流21469B/stderr0/无截断，整体382.032秒退出2，仍为 `GATEWAY_NORMAL_IDLE_EXIT_NOT_OBSERVED`：Gateway在180秒观察内未自行退出、清理为1，完整Gateway报告与业务after/联合计数未证，所属子进程清理完成。实证独审 `B-V52-RESTORE-ACTUAL-CHECK.json` SHA `5c975fae545b617576ed270d8a6003318e312a4af9d8feae22c506e9b1bbf866`，不能把CLI单独通过升级为模型就绪。本轮Gateway三次被拒来源已精准定位到官方model_catalog刷新（manifest主/备两次及OpenRouter目录一次）；不倒推所有历史轮。随后按[正常隔离配置片](planning/RR-HERMES-STARTUP-CONFIG-01.md)统一设置官方catalog关闭、10秒idle和工具禁用，配置实际结果见上文。

V53在当前197字节配置下再次取得CLI真实render/input-ready、两ACK各1、受控quit、CLI清理前与最终0；配置after仍为197字节及完整9d81233c摘要，CLI四项model/outbound/submit/tool计数0，missing24/denials0/content0。实际375.797秒/exit2，controller双流17415B/0无截断；Gateway约51.648秒ready，但仍未在原180秒闲退窗口内自然退出，清理前None/清理退出1、所属子进程COMPLETE、只留持久锁。完整Gateway报告、业务after与联合零模型仍未证明；CLI工具观察为 `NOT_OBSERVED`，不证明实际空工具集合。实证独审 `B-V53-RESTORE-ACTUAL-CHECK.json` SHA `ca04c7d3c1bf28265eff7f13be2b9610b7ef9dbcd488ae02d4946daf1bb8cb23` 与CLI部分核验 `B-V53-RESTORE-CLI-PARTIAL-CHECK.json` SHA `28abea580e869032f005f65cb1a8cc81e31d6c59ec288fede5060989710eac71`通过。查验见[新配置运行卡](trials/RR-HERMES-RUNTIME-V53.md)。

V54被动闲退诊断已实际执行，412.578秒/exit2，controller双流23772B/0无截断；CLI输入/ACK/quit/正常0与所属进程清理再次核实，Gateway自然退出、完整after及联合零模型仍未通过。七条实际中途快照证明官方arm=True、supervisor=manual、watcher进入且真实窗口10.0；第四次busy检查在已观察到CLI附着之前出现 `PROBE_FAILED / TrialRejected`，同busy帧最后直接helper为 `_kanban_busy / UNWIND`。因此下一必要兼容位置已收窄至看板闲退查询；精确policy code、被拒syscall/path/行尚 `NOT_PROVEN`，不得凭猜测放开权限或启用看板工具。实证独审 `B-V54-RESTORE-ACTUAL-CHECK.json` SHA `d800c4bfe2f6b792073b771cec852fb0b3806bb15152792208a9bcff378e8ad3`，因果范围核验 `B-V54-IDLE-CAUSAL-CHECK.json` SHA `137cbabdc113e621c59c44639a3062f8a0fe2ed84e6d3b5b7b1cc28e36ee9beb`；中途快照不代表终态计数。模型门仍关闭，不延长预算或强制stop伪正常。查验见[闲退观察卡](trials/RR-HERMES-IDLE-OBSERVATION.md)。

V55具名import-only诊断已单次执行，1.125秒/exit2，原双流8315B/6990B完整；在自身RUNTIME_PRECHECK被原ctypes NULL_HANDLE门拒绝，目标import尝试0/sourceverify=false、normal entry=false、模型/probe0。外层config197及完整SHA前后一致，但业务前后指纹与完整静止归属检查未到达，不能记通过。实证独审 `B-V55-IMPORT-ACTUAL-CHECK.json` SHA `38a1c9f526090d34e539b6f8dbd47302f12b0961f86d97b3f7e8d8884a49629c`。已确认该探针末尾重设hook丢失原初始化包装链；不能据此解释V54历史闲退拒绝。

V56实际20.609秒/exit2，原双流20373B/8118B完整；ctypes源验证、初始化一次NULL_HANDLE及闭窗、bootstrap环境安装已真实通过。但后续payload直接赋值再次把hook覆盖回正常入口，实际`entry_executed=true`/RUNTIME_MAIN，目标import receipt缺失；封闭audit在asyncio事件循环socketpair创建时拒绝，outbound_rejected=2，不能宣称零尝试或无main。model/probe0；业务before/after一致属于正常runtime finally，不能冒充目标导入后验。实证独审 `B-V56-IMPORT-ACTUAL-CHECK.json` SHA `d05de7a7dedda500c4603381d97be41b3fe5c97c58ff5429dbbe4710ee28d2c7`明确记录作用域违例。V57按真实最终hook赋值位置修复并新增完整写入/顶层语句组合检查，后续实际结果见下文；查验见[最终入口诊断卡](trials/RR-HERMES-KANBAN-IMPORT-V57.md)。

V57具名受守卫导入已实际通过，1.516秒/exit0，原双流5230B/7131B完整；normal entry=false，目标导入1次/completed及三源fresh验证通过，新增禁止attempt0。业务counts[2,1,1,2]和指纹504b4575前后一致，配置仍197字节/完整9d81233c；model/probe及四运行计数0、静止锁/渠道/MCP检查通过。实证独审 `B-V57-IMPORT-ACTUAL-CHECK.json` SHA `06f1b84943944c5e3bb254ce233287f40888b6ae2542bd3fa68f52d8ef1fe616`。原8条有界policy记录/4unique及stderr拒绝保留，不能称全程零拒绝；工具集合仍NOT_OBSERVED。此成功只属于受控import上下文，不能倒签V54的真实busy失败或升级Gateway自然退出、完整runtime后验和模型就绪；下一正常Gateway-only的被动同次异常采样将复用既有CLI证据。

V58正常Gateway-only被动采样已完成，73.297秒/controller退出0，状态明确为 `UNKNOWN_DIAG_CAPTURED`。原流13267B/0完整；owned-ready身份之后的单次同源样本为 `SQLITE_URI_REJECTED`，caught_at为busy_reason201，直接gate为_kanban_busy/UNWIND，公开原异常栈busy_reason199→_kanban_busy118（官方只读URI连接）。无CLI；本轮进程清理COMPLETE、Gateway清理前None/清理后1、只留持久锁，不能称自然0、完整后验或联合零模型。实证独审 `B-V58-IDLE-ACTUAL-CHECK.json` SHA `fdab507f45ac24d8da2f45eac2ee44844e104f75ac2daef6e6aab3a747c91abe`。不据此倒签所有历史拒绝，模型阶段未开始。

V59来源限定只读URI兼容器已通过root6项、独立6项vendor SQLite与原audit组合本地检查，原SQLite策略4项测试保持通过；不是Host运行验收。为覆盖已测约16秒CLI首接入而不依赖idle错误留驻，已在独审冻结门后实际只将同一隔离配置idle10改60，原180秒观察预算不变。唯一实际0.485秒/exit0，当前配置197字节/SHA256 `7ec6bdad36a2c1441a13738ed9def5f2745b9b62e80094d0a2d7e04fd93e5a28`、dev2080/ino731137/UID1001/0600/mtime_ns1795333097280639507；官方解析、catalog关闭/all工具禁用保持、197字节旧配置独占备份、锁释放/Gateway锁关闭及目录fsync通过。原8条policy拒绝保留，模型/probe0，本配置片未重采业务指纹、不证明实际空工具集合。原件 `STARTUP-CONFIG-V59-ACTUAL.*`、`V59-CONFIG-EXECUTOR-RECEIPT.json`，实际独审 `B-V59-CONFIG-ACTUAL-CHECK.json` SHA `b74858febc1972198a4d464d8f63c1876556e72bca7b13280ab30b892c552650` 已通过；完整正常链实际验收见下一段；原配置片证据继续保留。后续仅在正常链独核后进入原授权模型前置门，见[兼容任务](planning/RR-HERMES-IDLE-COMPAT-01.md)及[查验卡](trials/RR-HERMES-IDLE-COMPAT.md)。

V59完整正常Gateway+PTYCLI已实际通过并独审，311.609秒/controller0，OBSERVED；controller原流45542B/0无截断。CLI真实render/input-ready、describe/session ACK各1、受控quit、CLI0；Gateway在原180秒闲退观察内自然退出，清理前及最终0，own identity/official teardown/native exit/outer postcheck闭合、所属子进程COMPLETE、仅普通持久lock。双端配置197/7ec6前后一致，业务[2,1,1,2]及504b457550345191b391a551c2defc54ab87affa11727850e376a27152d844c6前后不变，模型HTTP/outbound/submit/tool尝试双端0，渠道/MCP0。Gateway URI等价转换3/3、原调用失败/不合规/诊断异常0、原绑定恢复；CLI不安装。Gateway实际五次工具定义观察均空，其中前两次disabled_all=false、后三次true；CLI工具NOT_OBSERVED保持。idle观测字段仍标中途，不用它代替父端wait自然退出证据。独审B-V59-RESTORE-ACTUAL-CHECK.json SHA0123ad1048c71f05dae77bdf4b8a0c1a717e8c8b42487cfddf8ea6060ef83f6d，原件/nonce/receipt/308绑定与已收报告真实accept再验通过。完整worker原流未单独保存，独审依据controller原流、已收报告、worker流哈希与有界公开摘录，未冒称独立重算全部worker字节。模型凭据与统一五次实际API预扣门仍未执行/实现，模型0；不据零模型启动成功称可聊天。

2026-11-23继续模型前置门：ROUTE05实际source-only独核已完整落盘，29绑定fresh一致，CHECK d439ea6c9001673d759d8ab185cd499755dd36b3493ec292ac51d0178d02859a；前轮额度错误发生在落盘后，不需重做。V60私有持久预算账本root临时FS8项通过，独审发现并修复unlock异常跳过close/掩盖主异常，冻结R1反例RED与修后6项GREEN均保存；独审B-V60-BUDGET-CHECK.json SHA89d9a5a7891331d0826d4b84d42f36695c3bed87b9a1ee86e9b406aa7d07ebe4，结论仅LOCAL_LEDGER。账本同授权3会话/5请求，在log和独立seal持久化后才callback，崩溃/未知不退款，替换/破损/两文件不一致拒绝；未初始化实际模型预算账本，也未证明所有SDK HTTP/重试/辅助旁路覆盖。默认路由及无副作用正常凭据预检仍未通过，凭据未读/模型0。下一具名GatewayAgent调用索引reader06独审后采集，复用旧文本，不重放ROUTE04或V59；见[模型门任务](planning/RR-HERMES-MODEL-GATE-01.md)及[查验卡](trials/RR-HERMES-MODEL-GATE.md)。

2026-11-09 用户要求接入现有 WSL Hermes 手测，当前优先 [RR-HERMES-USER-TRIAL-01](planning/RR-HERMES-USER-TRIAL-01.md)。真实 SDK 预检确认原 39de 插件将 `name` 实现为方法，而当前官方接口要求字符串属性。最小 `@property` 修复已通过回归与独审，派生包为 `d6cc57324d1e8fc801ce9d91da4befe323e7c208cdcc1fdefb6c5e391c5015c4`。

本轮 setup 仅执行一次，插件与配置已安装至 `/home/hechao/life-engine-rr-validation/rr-20261023-01`，Core 校验返回 `TrialRejected: READ_OUTSIDE_ALLOWLIST`，结果 `UNKNOWN`。其原始流、marker 与回执均保留，record/recall 未执行。首份快照证明当时 store 仅有 `host`、`provider`。只读诊断证实正常 Shanghai 时区数据读取会触发相同拒绝，原 setup 的具体被拒路径未捕获。

首次同目录恢复中，真实官方 SDK 身份与名称契约检查均已通过，真实 Core 导入检查子进程一次、退出码 0。后续初始化仍返回 `PROVIDER_UNAVAILABLE / UNKNOWN`，该次具体拒绝对象未输出。当时快照保存 206 个文件及 39 个目录元数据和摘要，`state.json` 与 `install/registry.json` 尚不存在，partial Core 目录保留。静态独审确认测试守卫把正常 SQLite `file:///...?...` URI 当普通路径误拒，并遗漏必要的纯 RAM `:memory:` 分支，随后按下段修复并重验。产品源码、Schema 和原失败证据不改。模型请求为 0，CLI 自动分发、实际模型回答及自然度仍未验证。

SQLite 工具修复经独审后，单次 RESUME 已实际通过，真实 Core 初始化完成，唯一导入检查子进程退出 0，父子守卫拒绝记录均为空。随后 record 单次返回 `STORE_COUNTS_FAILED / UNKNOWN`，没有守卫拒绝、没有额外导入子进程，也未出现 `HOOK_FAILED`。当时决定另行观察 canonical 存储数量与 `service.recall('白塔铜钥匙')` 的筛选命中数，避免把相关性过滤结果直接当作全库计数。原 record 回执保留，原独立 recall 命令未执行。成功结果里的 `NON_POLICY_FAILURE` 诊断字段是空错误值的默认分类，独审已注明它不代表实际异常，业务接受条件另有显式断言。

后续单次观察已实际执行并通过独立原件审核，确认 RP 轮次 2、Soul 记录 1、canonical 回忆 1、汇总游标 2，前后业务记录指纹和游标一致，回忆来源为 `ROLEPLAY_RECALL / FICTIONAL_SHARED_EXPERIENCE / ACCEPTED`。新进程中真实官方 provider 的长问句及引用关键词预取均返回第三层与扮演边界，二者各命中 1、上下文各 409 字节且摘要一致；旧拼接查询命中 0，证实此前计数 oracle 混用了相关性结果。原 record 的 `UNKNOWN` 保留，原独立 recall 命令未执行。本次观察允许同目录正常 Core 运行元数据写，未请求新增轮次、汇总或 flush，模型与额外 probe 均为 0。证据见私有 `OBSERVATION-ACTUAL.*`、独审 CHECK `298193c6` / REVIEW `6813a3dd`，试用方法见[观察卡](trials/RR-HERMES-ZERO-MODEL-OBSERVATION.md)。

官方 loader/MemoryManager 核验已单次执行，结果 `UNKNOWN / MODULE_NOT_FOUND`，具体模块名未在原输出白名单中，仍未知。只在本次新 Profile 修正了初始 fixture 的 YAML 配置并保存唯一备份，新配置为 32 字节、SHA256 `fb1f3695da2f1dffb1341f837452b6d7b0d3719bc609580e609c380322ce48d9`。回执证明先行 `sysconfig.get_paths()` 已返回，该次真实 `load_config()` 是否达到及解析是否成功未获证明。原官方加载 nonce 不重放；旧配置 pin 已失效。随后通过当时运行的同 UID Hermes 进程公开依赖路径和分阶段导入诊断定位环境差异，禁止导出凭据、安装或 bootstrap。证据见 `OFFICIAL-LOADER-ACTUAL.*` 及独审 CHECK `a9c21098` / REVIEW `6078c633`，范围见[官方加载试用卡](trials/RR-HERMES-OFFICIAL-LOADER.md)。模型累计仍为 0。

后续固定 PID 512 的公开环境与静态导入诊断已取得证据，`hermes_cli.config` 与 `plugins.memory` 缺少 `ruamel`，进程公开 `PYTHONPATH` 指向已安装的 `94dee…/venv/lib/python3.14/site-packages`。它未进入隔离脚本的搜索路径；该证据只支持具体进程的依赖路径差异，未证明整体环境 ABI 或官方加载成功。

2026-11-10 单次 C 路线依赖复用测试在 `SITE_ANCESTOR_REJECTED` 停止，尚未导入新增 Root 的代码。固定目录元数据诊断确认 `.hermes` 为当前用户所有的 `0700` 私有目录，后续 `installs` 至 site-packages 的八级目录均为同 UID/GID `1001:1001`、`0775`，没有链接。随后准备目录元数据限定清单，以具名且身份一致的已观察目录和外层私有锚点进行临时工具校准；未知目录、文件写权限及其他既有拒绝继续保留，原工具和实际失败原件保持。该次尚未达到官方 loader 验证，后续结果见本节首段。

以下保留早期候选与环境路线记录，按上方本轮试用任务继续。

后续交付按[2026-11-04规划](planning/ROLEPLAY-RECALL-DELIVERY-PLAN-2026-11-04.md)串行推进，先完成本地候选差异与版本选择，再补环境准入并进入一次受控真实体验。H10具名单次只读已执行，PM源码摘要变化触发停止，未输出片段；实际证据独审与root复核已完成，未进入Hermes启动或模型验收。
[候选版本对齐](planning/RR-CANDIDATE-ALIGN-01.md)已完成本地只读分析及独审。建议后续部署提案选用SHA `39de97b51568d6fe393b1436f9af42fa3f424a3cfe0dcb1581e5b3866420a753`、manifest `35c6717c8d6c96c0231eaa7284887f0aeb4e5c85e40d9d99c02be45a4d11fb1d`的108内容文件候选。两包5份Python变更及配置兼容已对齐，187当前源与原全量一致；此次复核既有证据，未重跑测试。新候选部署权限尚未授予，原027219权限仍绑定旧包。试用见[候选查验卡](trials/RR-CANDIDATE-ALIGN.md)，最终绑定见私有ROOT-ALIGN-VERIFICATION.json。

分阶段任务见[后续开发规划（2026-10-22）](planning/ROLEPLAY-RECALL-NEXT-PLAN-2026-10-22.md)。用户已授权本地阶段自主实施与修复；既有 Host、模型、发送、Schema/迁移边界保持。

本地实施进度（2026-10-22）：P0源快照、逐文件摘要、限定独立审核与合成入口验证已完成；
这不表示全部既有代码已逐行审过。P1 `RR-EVAL-01` 已有局部独审、局部测试和双运行一致报告，
如实记录质量缺口；其安全PASS仅覆盖当时19类探针，不代表整个基线安全。

基线深审新增两项已复现阻断：通用Memory写入口可绕过回忆录来源/受众限制；
Provider默认查询20条可能使后续轮次不再汇总。`RR-SAFETY-01` 已有修前失败证据、
写门补丁、局部回归、限定独立审核及源码绑定全量回归已通过。
查询完整性切片 `RR-QUERY-COMPLETE-01` 已实现：Owner单事务完整有界扫描，
超预算明确失败且不写部分Soul回忆或推进游标；旧query行为保持。
61项局部回归与独立代码审核/4项边界复核通过；本切片源码绑定全量回归通过。
P2首项RR-TURN-BYTES-01已复现并最小修复单轮正文UTF-8字节边界：
28项局部回归及独审/独立4项测试通过，源码绑定全量回归通过。
试用见[单轮字节边界试用卡](trials/RR-TURN-BYTES.md)。
RR-FLUSH-CURSOR-01已有修前实际反例及候选修复：损坏游标明确CURSOR_INVALID，
不重置、不重放或迁移；51项局部回归与独审/5项独立边界验证通过。
源码绑定全量回归通过；试用见[游标校验卡](trials/RR-FLUSH-CURSOR.md)。
P2计数游标原缺口已复现：删除旧轮后新增轮被跳过；注入同创建时间与较小新ID会漏新轮、重复旧轮。
用户传入at倒序不改变Core创建时间，这项未复现为排序漏洞。
现有审计顺序的无迁移方案已有候选实现：[追加历史切片](planning/RR-FLUSH-APPEND-01.md)。
Owner单事务追加证明与审计顺序、历史变动拒绝、损坏分类及预算已通过125项局部回归和独审。
同源双运行评测一致，102次安全检查通过，原质量缺口保留；源码绑定全量回归通过。
试用见[追加历史卡](trials/RR-FLUSH-APPEND.md)。
P2已验证纯追加路径的局部边界；历史合法编辑后会持续拒绝汇总，自动恢复/旧错漏修复未实现，不标全部历史体验完成。
P3按[召回任务书](planning/RR-RETRIEVAL-01.md)完成本地实现：最终同源双评测9/10检索门槛MET，
全部28 required安全探针ID覆盖、实际65次检查PASS；paraphrase漏召回及摘要2/3仍为GAP。
编号定位兼容已恢复；移除编号导致跨边界拼接英文词的问题已修复。
最终源码29项局部回归、独审及11组独立边界复验通过；源码绑定全量回归通过。
单文件插件的隔离FILES包导入验证已通过；试用见[召回选择卡](trials/RR-RETRIEVAL.md)。
P4[摘要选择](planning/RR-SUMMARY-01.md)已完成本地验收：83项局部回归、独审及4组独立边界通过，
同源双评测摘要三项片段全部保留，检索结果与P3一致；源码绑定全量回归通过。
旧策略未完成批次升级时明确幂等冲突且不改数据，同版本失败重试通过；没有自动恢复旧冲突。
试用见[摘要覆盖卡](trials/RR-SUMMARY.md)。相关入口文档已完成限定独立复审。
P0–P4本轮验收已收口。用户随后明确有额度继续本地主线，已恢复每5小时续接检查。
新增[汇总冲突错误码](planning/RR-FLUSH-ERROR-01.md)：43项局部及独审通过，源码绑定全量通过；
不修改Core、摘要、检索或自动恢复。后续逐片确定明确价值与范围，不为消耗额度扩张功能。
[候选查看与接受](planning/RR-RECALL-ACCEPT-01.md)已完成本地验收；
不包含遗忘、批量管理或正文导出。旧全量不代表新工具通过。
候选源码已有70项局部及独立审核/3组真实CLI边界通过，源码绑定全量通过。
同一冻结候选的完整包已通过9步本地解压安装/接受/重放/跨进程召回冒烟及限定独立复核，
181份源码绑定不变；最终全量通过后已另存 `rr-package-smoke-01/FINAL-VERIFICATION.json`，
冻结包内部候选标签保留为历史记录，外置回执绑定其原hash；不代表Host加载或模型验收。
用户已明确授权[隔离目标与预算合同](planning/RR-HOST-EXPERIENCE-01.md)的限定范围。
零模型Host预检及独立证据复审均为`HOST_GAP`：实际版本/依赖与启动隔离、dotenv回退、
工具/MCP关闭及跨重试/辅助调用的五次实际API硬上限仍缺证。没有进入安装或模型阶段。
仅原合同固定包获授权，较新本地包不自动替换。
实际模型请求尚为零，三会话/五请求上限及发送、生产数据隔离门禁保留。
仅当前快照的22个已读程序文件及28项路径元数据未发现链接/越界，不能倒推先前读取时无TOCTOU；
未执行入口、未创建目标。静态预检与路径核查不证明真实插件加载、隔离或模型请求硬限。
本轮续跑新增[汇总重试生命周期切片](planning/RR-FLUSH-LIFECYCLE-01.md)：
已在临时合成数据复现candidate写成功/cursor失败后，隐藏该candidate再accept重试会产生可见后继。
这是可信Owner的调用方重试策略差异，不声称跨用户权限绕过。修复已有91项局部与独审/4组真实CLI检查通过，
源码绑定全量通过；新98文件冻结包的9步正常/4步隐藏拒绝验证及限定独审通过，
外置最终回执见`rr-lifecycle-package-smoke-01/FINAL-VERIFICATION.json`。
试用见[生命周期卡](trials/RR-FLUSH-LIFECYCLE.md)。Core权限、旧安全断言和Schema保持。
[Provider配置隔离](planning/RR-PROVIDER-CONFIG-01.md)已有39项局部及独审/4组独立边界通过，
源码绑定全量通过；完整配置/显式环境目标、精确bool写开关与固定诊断已本地验收。
同候选100文件包的9步正常链、3步installed wrapper/Core合成验证与限定独审通过；
SDK为内存替身，坏配置零构造/零监控目标访问；全量终态已绑定外置
`rr-provider-package-smoke-01/FINAL-VERIFICATION.json`，非真实Host证据。
[手动flush参数保护](planning/RR-FLUSH-ARGUMENT-01.md)已有35项局部与独立参数边界复验通过，
源码绑定全量通过，现有shared检查函数不变。
同候选102文件包的9正常/3wrapper与2包内参数拒绝探针及限定独审通过；
最终全量绑定在`rr-argument-package-smoke-01/FINAL-VERIFICATION.json`，不代表该新包获真实部署授权。
Unicode范围中的部分标点/符号可凑出强匹配的临时合成反例已由下方Unicode切片闭环。
旧包空runtime/Profile路径落当前目录的反例已由下方安装参数切片验收闭环；
这些验证不表示真实环境已发生串角色或包损坏。
[缓存核验切片](planning/RR-INSTALL-CACHE-01.md)已完成38项局部回归、独立复审及源码绑定全量。
既存缓存须核完整摘要；计划摘要与冻结之间源变化的独立反例已闭环。
同源104文件新包的9步正常链、3步wrapper替身及私有缓存篡改拒绝探针通过限定独审，
真实全量终态已绑定`rr-cache-package-smoke-01/FINAL-VERIFICATION.json`；不是全安装事务或Host证据。
试用见[缓存核验卡](trials/RR-INSTALL-CACHE.md)。
[安装路径参数切片](planning/RR-INSTALL-ARGUMENT-01.md)已通过44项局部、独立审核及源码绑定全量，
空/空白三路径和解析错误均在业务访问前固定拒绝，缓存算法不变。
106内容文件新包的9正常/3wrapper/缓存拒绝及4参数拒绝探针经限定独审通过，
实际全量已绑定`rr-install-argument-package-smoke-01/FINAL-VERIFICATION.json`。
试用见[安装路径参数卡](trials/RR-INSTALL-ARGUMENT.md)。
[Unicode词面类别](planning/RR-RETRIEVAL-UNICODE-01.md)已完成本地验收，独审发现的标签空白兼容回退也已修复。
最终65项局部通过，独立56标签对照及边界验证通过，双评测一致且每次65次安全检查通过；同义改写仍为GAP。
源码绑定全量通过，108内容文件新包的正常链、wrapper、缓存/参数拒绝及5项installed selector检查经限定独审通过，
实际全量已绑定`rr-unicode-package-smoke-01/FINAL-VERIFICATION.json`。
试用见[Unicode词面边界卡](trials/RR-RETRIEVAL-UNICODE.md)。Mark仍按码位计数，不证明语义理解。
Host预检已独立收口为HOST_GAP，不与本片并行安装或调用模型；其既有授权不自动覆盖较新包。
固定语料唯一同义漏召回继续保留，不加地点同义词硬凑分数。后续逐片立合同与独审，不混入当前修复。
新增本地行为核查已复现来源封锁边界：同角色两批共用source_id，删除第一条后第二条仍可读，
新RP轮保留，但后续flush返回MemoryNotAvailable，失败不推进游标/不新增业务写。
这不表示应放宽删除安全；“只忘一段但继续记录新经历”的来源粒度需要独立设计决策，尚未实现。
[遗忘粒度决策稿](planning/RR-FORGET-SOURCE-DESIGN.md)建议保留现有来源封锁；局部遗忘协议仍为设计，未实施。
P0既有代码仅有限定审核，本轮通过不等于所有dirty代码已逐行审查或已形成干净main。
未改变Schema、未向真实Host部署，历史全量记录不代表新候选通过。

本轮问题驱动顺序已收齐，没有另一片证据与合同齐备的本地小修；不表示整个代码库没有未知缺陷。
已停止`life-engine-5`每5小时开发续跑，避免在等待体验或环境决策时重复检查与新增无依据功能。

用户随后要求继续，新增[H0环境准备任务书](planning/RR-HOST-PREPARATION-01.md)：
六门设计及只读库存检查器已完成限定独审，21项离线测试通过；审核发现的祖先失效、
枚举超取和读后失效分支均已修复并独立复验。最终检查器SHA为
`9a993bbb9650582e4fb454d353ccc14557afd8af8b5860466dcb73ccf1ccf99e`。
私有`rr-host-preparation-design-01/ROOT-H0-LOCAL-VERIFICATION.json`绑定实际日志、源码及独审，
试用见[H0离线卡](trials/RR-HOST-H0-OFFLINE.md)。21项测试中的Linux调用均为替身。
2026-10-25用户给予H0增量授权，在原已运行Ubuntu中单次执行该检查器；结果`UNKNOWN`、退出2。
`bin/python3`为链接，未跟随/未取目标hash；`lib64`不存在。仅在固定lib候选链读到pip 26.2.1的METADATA，
共12次目录操作、3个枚举项、1份元数据/4617字节；不能据此推断整个Hermes依赖缺失或齐全。
执行回执见私有`H0-ACTUAL-COMMANDS/INVENTORY/TERMINAL.json`；实际证据限定独审通过，
最终绑定在`ROOT-H0-ACTUAL-VERIFICATION.json`。通过的是范围/回执复核，库存完整性仍为UNKNOWN。
未执行managed解释器或Hermes、未安装/改写Host、未调用模型；六门保持HOST_GAP，不自动跟随链接或扩大读取。
今日轻量复核187份源及冻结包仍匹配上轮证据，没有重复全量，不以静态依赖库存替代Host准入。

用户要求继续多智能体自循环，已推进[H1解释器链接准备及受限观察](planning/RR-HOST-H1-LINK-01.md)：
范围限定同bin三个具名候选及一个常规终点摘要。
设计、实现及完整payload已完成限定独审；18项离线测试及4个独立边界探针通过，
复核发现的真实close错误吞掉分支已最小修复。完整payload SHA为
`48d5294715d2caf3e70acfc8d8f5cb587054444c0ec3bad6b15b05e53c393c4f`。
私有`rr-host-h1-link-01/ROOT-H1-LOCAL-VERIFICATION.json`绑定base/扩展/builder/完整payload与实际日志，
[H1离线试用卡](trials/RR-HOST-H1-OFFLINE.md)已交付。
用户随后给予具名H1增量授权，2026-10-31按已审完整payload单次执行：
观察到`python3 → python3.14`，终点为常规文件；摘要读取前触发`H1_BUDGET_EXCEEDED`，
退出2、结果UNKNOWN。计数为7次目录操作、2个候选、1次readlink、接受文本10字节、终点内容读取0字节。
终点摘要/精确大小未收取，不能提高预算或将路径观察升级为解释器可运行。
实际回执保存在私有`H1-ACTUAL-COMMANDS/OBSERVATION/TERMINAL.json`；限定独立证据复核通过，
最终绑定在`ROOT-H1-ACTUAL-VERIFICATION.json`。未完成hash后的全链终验，不能把初步链观察写成完整核验通过。
未执行managed解释器/Hermes或模型，没有重跑H0或修改产品源码；六门保持HOST_GAP。

用户批准开始下一步，新增[H2终点元数据准备](planning/RR-HOST-H2-METADATA-01.md)。
本片只补regular类型与大小，终点内容读取预算严格为0，不hash、不增加H1的64MiB上限。
设计、范围复查及完整payload已通过限定独立代码审核；15项离线测试和4个独立mock边界探针通过。
完整payload SHA为`24bd2d9e4a857976f2bf5dd905857965e6a2cf5ec702e45010359b7c7b7b93fb`；
私有`rr-host-h2-metadata-01/ROOT-H2-LOCAL-VERIFICATION.json`绑定来源、实际日志与独审。
187产品源及用户脚本保持；未重复产品全量。试用见[H2离线卡](trials/RR-HOST-H2-OFFLINE.md)。
用户随后对具名H2元数据只读范围回答“好”，2026-10-31按已审payload单次执行，exit0/stderr空。
本次观察`python3 → python3.14`，终点regular、大小115747328字节（约110.39MiB）；
7次目录操作、2候选、1次readlink、接受文本10字节、末尾2项复核通过，终点内容读取0字节。
实际证据限定独审通过，私有`ROOT-H2-ACTUAL-VERIFICATION.json`绑定授权、执行原件与复审；
回执查验见[H2实际观察卡](trials/RR-HOST-H2-ACTUAL.md)，单次许可已消费，不自动重跑。
这只是本次静态元数据快照，不倒签H1旧时刻的大小，不证明摘要、解释器运行或Hermes可用；六门保持HOST_GAP。
已知实际大小后才另提摘要预算，依赖定位/启动/模型不混入本片。

用户随后要求继续且不再人工审核，新增[H3固定终点摘要](planning/RR-HOST-H3-DIGEST-01.md)：
仅同一python3.14终点、当前大小必须115747328，新H3独立内容预算精确同值；原H1/H2不改。
设计、范围与完整payload代码审核已通过；18项离线测试及3个独立mock边界探针通过。
完整payload SHA为`cbe359cddf8897eade7e9ef26ed00d1fe37d8ce47dd5da46ab4c4667faed0e6a`。
2026-10-31按冻结范围单次实际执行成功：读取115747328字节、1767次read、单次open/digest，pending0、file_close_failures0、末尾2项链复核通过；exit0/stderr空。
终点SHA256为`8dfa9757a52b9c3edf1dedaaa2a7a8c40ea4beb058f20e90bdd47b48f3b1b176`。
实际回执限定独审通过，私有`rr-host-h3-digest-01/ROOT-H3-ACTUAL-VERIFICATION.json`绑定完整证据；单次许可已消费。
187产品源及用户脚本不变，未重复产品全量；不保存文件内容，不运行managed解释器/Hermes或模型。
该摘要没有官方参考值，不证明来源可信或运行版本；六门仍HOST_GAP，不升级为真实体验通过。
试用见[H3摘要卡](trials/RR-HOST-H3-DIGEST.md)。

继续[H4解释器运行准入设计](planning/RR-HOST-H4-RUNTIME-DESIGN-01.md)，仅Windows既有证据与方案独审。
修订设计已通过独审，root核8项输入与最终task/design/回执一致；纯设计交付完成，无运行器实现或测试。
审核已纠正把官方认证与强OS沙箱一律作为版本观测前置的过度要求，原六门不改，也不承诺flags/env提供强隔离。
该最小合同及监督范围已落实到下述H5/H6；设计不等于取得版本观测。
该设计本身不提供运行证据；下述H7已取得候选自报版本/ABI标签，扩展ABI兼容仍未验证，不凭摘要或flags推定可信/无副作用。
试用见[准入设计卡](trials/RR-HOST-H4-DESIGN.md)。

新增[H5单次版本观测运行器](planning/RR-HOST-H5-VERSION-01.md)本地准备，固定target、HOME/cwd及输出/时间/收尾范围。
设计与范围已通过独立审核；进程组编号复用问题已在设计中修正，观测5秒加收尾1秒，未声称阻塞syscall绝对硬限。
新增stub失败基线已实际运行（14项、6failures/5errors、exit1），不是产品回归故障；上轮实现因额度受限中断。
2026-11-01额度恢复后复用同一代理实施，首个完整候选19项离线通过。
独审发现的/tmp与HOME未计入统一目录预算已最小修复：修前反例失败，修后22项离线通过，3项独立目录边界复验通过。
最终完整payload为`4b2f04b18af5fffc33a91a73200bdc2f9b0a36f8f21161a95eef4d8337752ed8`，48项来源绑定及187产品源复核一致。
限定代码审核通过，私有`ROOT-H5-LOCAL-VERIFICATION.json`已绑定；该片保留的原始输出收证缺口已由下述H6本地验收补齐；H5单独payload仍不是完整收证入口。
H5单独payload无独立真实许可；受限版本观测由下述H7具名授权执行提供，不等于Hermes启动。
试用见[H5离线卡](trials/RR-HOST-H5-VERSION.md)。

继续[H6有界原始输出收证](planning/RR-HOST-H6-EVIDENCE-01.md)，固定H5完整来源，只补机器帧和Windows私有接收器。
最终设计及范围已通过独审，Windows Peek管道限制和仅BROKEN_PIPE作为EOF的口径已固定。
首个完整候选独审发现的类型宽松比较、中间regular及逐命令元数据缺失三项问题已修复；最终21项离线通过，4组独立前后源绑定探针通过。
新增repair测试模块原终态仅运行后补绑定的限制如实保留，由独立前后绑定探针补验，不冒称原运行前hash。
完整payload为`b0935000bd90644a7ff2d3f69b0210137873a1185c3b3023cf11f8dd4da97389`，receiver为`030ec9215f07ee84bacea877f9764de3196b4efd0daabdb1ef6a563a6b3ea5e1`。
56项来源及187产品源复核一致，限定代码审核通过；私有`ROOT-H6-LOCAL-VERIFICATION.json`绑定日志、修复及独审。
另完成本机真实Win32/CRT匿名管道3字节检查及独立回执审核，只证明本机管道兼容；后续WSL stdin与机器帧本次兼容证据见H7。
[具名真实范围提案](planning/RR-HOST-H5-H6-ACTUAL-PROPOSAL.md)及调用器静态审核后，用户明确“可以”，已登记专项授权并单次调用。
实际退出2、UNKNOWN/FORMAT_REJECTED，未取得版本；ACTUAL和内部STARTED未创建，按冻结代码门顺序推断未启动WSL/目标，但没有独立进程trace。
失败回执独审完成，私有ROOT-H6-ACTUAL-VERIFICATION.json绑定。事后诊断发现AUTH文件path/fd的ctime不一致，足触同码；原次精确if未记录，不倒签确定分支。
该H6外部调用授权已消费、不重试；旧AUTHORIZED文件仅保留历史，AUTHORIZATION-CONSUMED-RECEIPT明确不可重放。该次未证明WSL stdin或managed版本，下述H7另次具名授权提供限定证据；模型实际0。
试用见[H6离线卡](trials/RR-HOST-H6-EVIDENCE.md)。

[H7 Windows来源身份与生命周期修复](planning/RR-HOST-H7-SOURCE-IDENTITY-01.md)已完成本地验收，保留ChangeTime检测，不删除时间字段或弱化安全拒绝。
新版本以独立root/task/auth-id拒旧授权，并把持久单次调用标记前移覆盖ACTUAL前失败；设计已通过独审，本地候选11项测试通过。
完整receiver为`44de30908f8407146ff7a0da2411717e4fbe9e6d2447e8d5464b244fb7d72f76`、惰性invoker实盘为`5d48d45dbbd2719f13c5a269a68b412c523f09041d3ae0b880c1a847473964b2`。
47项冻结来源与原测试终态已复核；额度恢复后同一代理完成代码独审，5组独立探针通过，12个身份字段的变化检测保持。
固定旧H6 AUTH的本机只读诊断通过：Python两ctime仍不等，新NativeReader正确返回479字节且哈希不变；不是Host验收，也不恢复旧许可。
完整bundle重构及全部最终回执绑定在私有`ROOT-H7-LOCAL-VERIFICATION.json`，187产品源/用户脚本/旧证据保持，无重复全量。
[H7修复版单次真实提案](planning/RR-HOST-H7-ACTUAL-PROPOSAL.md)获用户明确“可以”；新AUTH/permit与派生脚本仅两数据字段的差异经独审后，单次实际调用成功，outer/list/target均exit0、stderr空。
候选解释器自报CPython 3.14.7 final（version_info=[3,14,7,"final",0]），hexversion=51251184、abiflags为空、cache_tag=cpython-314。
本次9目录/2候选/1readlink/接受文本10字节，前后链复核4项；launch/reaped/group_absent各1，目标stdout65字节、stderr0，外层机器帧970字节。
原始流、frame、版本tuple与来源/授权/时间/预算回执已逐项核验并通过限定实际独审；最终绑定见私有`ROOT-H7-ACTUAL-VERIFICATION.json`，查验见[H7实际回执卡](trials/RR-HOST-H7-ACTUAL.md)。
本次WSL文件stdin与机器帧通道实际兼容观察成功；进程组/临时HOME收尾来自冻结运行器报告，不是额外Host查询或独立trace，不编造Linux逐阶段时长。
新H7许可已消费，INVOKER-ATTEMPT及消费回执保留；不重试、不复用旧H6授权。binary_bytes=0仅额外用户态读取/重hash计数，不代表内核执行加载零读取。
本次只补候选自报版本与ABI标签，不证明官方发行来源、扩展ABI兼容、Hermes依赖/启动/隔离或模型请求硬上限；实际模型0，整体HOST_GAP、W1/M1/Schema/发送门禁保持。

继续[H8入口规则时效与缺选行](planning/RR-HOST-H8-DEPENDENCY-ENTRY-01.md)本地准备：先核三份旧源码摘要，再同次缓冲补固定PM行窗。
正式设计、代码及5组独立边界探针通过限定独审；最终候选19项本地测试通过，42项来源/日志绑定及Guest/receiver/invoker纯重构一致。
[具名只读提案](planning/RR-HOST-H8-ACTUAL-PROPOSAL.md)及默认禁用模板已通过静态独审；私有ROOT-H8-LOCAL-VERIFICATION.json绑定最终证据。
2026-11-04具名单次实际读取在第一份launcher处发现摘要变化，返回SOURCE_CHANGED_REVIEW_REQUIRED并提前停止。实际文件7579字节，SHA为`fcdfc694152e959444e9762564dacf0f54907d45c936ba9ef98194f8d8657add`；7目录/1文件尝试，后两份源码及PM行窗未观察。
独立实际审计与root原件绑定复核完成，回执为私有ROOT-H8-ACTUAL-VERIFICATION.json；该次许可已消费。入口变化已由下述H9完成限定源码审阅，实际venv与Hermes体验仍HOST_GAP。试用见[实际源码变化卡](trials/RR-HOST-H8-ACTUAL.md)。
试用见[H8离线卡](trials/RR-HOST-H8-DEPENDENCY-ENTRY.md)。

H9[单launcher变更审阅工具](planning/RR-HOST-H9-LAUNCHER-REVIEW-01.md)，设计、代码及5组独立边界探针通过限定独审，最终13项本地测试通过；46项来源/日志及三artifact纯重构已核。
[具名读取提案](planning/RR-HOST-H9-ACTUAL-PROPOSAL.md)和默认禁用模板通过静态独审，私有ROOT-H9-LOCAL-VERIFICATION.json绑定最终证据。[试用卡](trials/RR-HOST-H9-LAUNCHER-REVIEW.md)可复验本地行为。
2026-11-04用户批准具名单次读取，已取得133行完整程序材料，7579字节，SHA为`fcdfc694152e959444e9762564dacf0f54907d45c936ba9ef98194f8d8657add`；outer/list/target均exit0、stderr空。两代理完成实际证据和源码交叉审核，root最终复核绑定于私有ROOT-H9-ACTUAL-VERIFICATION.json。[实际查验卡](trials/RR-HOST-H9-ACTUAL.md)保存复验步骤。
旧72条已存行仅第2行不同；把当前第2行替回旧文本，重建SHA精确命中旧c7c5基线，支持解释器路径这一行变化。当前入口指向`python-3.14.9+20261021-linux-x64/bin/python3`，该目标存在/身份/实际版本尚未观察，H7对旧3.14.7候选的证据仅覆盖原目标。
源码中的恢复写入、子进程及relaunch分支仍可见，`--print-runtime-command`也经过恢复逻辑。当前baseline_accepted=false，本次读取许可已消费，实际模型请求0。后续先补bootstrap/PM当前选择规则，再分别核新解释器候选及其余Host门禁。
[H10选址规则核验](planning/RR-HOST-H10-SELECTOR-01.md)设计、代码及独立mock边界审核通过，最终23项本地测试通过，42项来源/日志及三artifact纯重构已核。
[具名单次提案](planning/RR-HOST-H10-ACTUAL-PROPOSAL.md)与默认禁用模板已过静态审核，最终绑定见私有ROOT-H10-LOCAL-VERIFICATION.json；[试用卡](trials/RR-HOST-H10-SELECTOR.md)提供本地复验步骤。独审探针证据保留在工具回执及如实标记的审计摘录中。
[六门准入表](planning/RR-HOST-ADMISSION-EVIDENCE-2026-11-04.md)已完成本地静态复审和凭据/读写范围/请求预算措辞澄清，最终绑定见私有ROOT-ADMISSION-LEDGER-VERIFICATION.json。
[独立召回基线](planning/RR-RECALL-BASELINE-02.md)完成案例审、6项runner替身单测、代码独审及两次本地合成运行，原始报告完全相同。固定14题中9MET/5GAP，3个目标遗漏、2个共享套话负例出现误注入；总prompt5029字节，各次25项来源/render局部检查通过，其他旧安全phase未运行。策略与预期未改，因果解释待独立配对干预。[配对焦点研究](planning/RR-QUERY-FOCUS-STUDY-01.md)已完成独立主题和文本索引规则修订，案例/单候选设计与私有代码经独审后，已完成一次本地合成配对实验：新12题8→12MET，固定14题9→10MET，旧v1检索10题9→9MET。最终实际证据独审及root绑定复核已通过，155项局部来源/render检查通过，其他五个安全phase未运行。仅具备另立产品接入任务的资格，候选尚未改入产品。下一[产品接入切片](planning/RR-QUERY-FOCUS-01.md)已立任务，接入前双例预检已复现新增漏召回：原策略两题MET，固定候选两题GAP，因此拒绝本版产品接入。实际证据独审与root复核已通过，原2MET→候选0MET、两目标遗漏，6项局部检查通过，其余五个安全phase未执行；产品源码未改，未运行无必要的全量。详见[查验卡](trials/RR-QUERY-FOCUS-01-ACTUAL.md)和私有ROOT-QUERY-FOCUS-FINAL-VERIFICATION.json；该版接入停止，不扩规则或改预期追分。实际证据见[查验卡](trials/RR-QUERY-FOCUS-STUDY-01-ACTUAL.md)和私有ROOT-FOCUS-FINAL-VERIFICATION.json。[实际查验卡](trials/RR-RECALL-BASELINE-02-ACTUAL.md)及私有ROOT-BASELINE-VERIFICATION.json绑定结果。
H10已观察两文件摘要，PM固定行窗因摘要变化未导出。执行前独审判定本轮一般推进回复的真实Host授权语境有歧义，HOST_NOT_AUTHORIZED；AUTHORITY-HOLD.json保留准备数据及停用决定，无调用标记/ACTUAL，尝试未消费。用户现已明确回复“授权上述 H10 单次只读范围”，批准回执为私有H10-EXPLICIT-USER-APPROVAL.json（607c913e…）。旧歧义准备和停用原件保留；重新签发许可并通过PREEXEC R2后已单次运行固定系统Python读取探针；bootstrap摘要匹配，PM摘要为40b5fb014b07ad7c7187352bacb9b79581da4c1304d2e86768eb5dfd95a2ea2b，与旧基线不同，帧SOURCE_CHANGED_REVIEW_REQUIRED，外层UNKNOWN/CAPTURE_INCOMPLETE。11目录、2文件、57192字节、close_failures=0、resources_closed=true，snippets=null；许可已消费，不重试。实际证据独审及root复核通过，见[实际查验卡](trials/RR-HOST-H10-ACTUAL.md)与私有ROOT-H10-ACTUAL-VERIFICATION.json；未启动Hermes或调用模型，Host清理仍HOST_CLEANUP_NOT_PROVEN。下一[H11程序审阅工具](planning/RR-HOST-H11-PM-REVIEW-01.md)已完成本地实现，16项替身测试通过，37份来源及三产物已冻结，独立代码与边界审核通过；具名提案及默认禁用模板静态审核、root完整来源绑定复核已通过，本地准备完成；[H11具名提案](planning/RR-HOST-H11-ACTUAL-PROPOSAL.md)的PM完整脱敏正文保存范围已获明确批准，许可数据与派生脚本经独立PREEXEC通过后已单次读取成功。27819字节、6目录/1文件、close_failures=0、590行/0脱敏，摘要40b5匹配观察锚点，MATCHED_FOR_REVIEW且baseline_accepted=false。实际证据、规则独审与root复核已完成，许可已消费。已确认选择字段packages.venv.environment及活动Home/owner-store分支，激活含恢复、lease、.pth和进程环境修改。实际venv、ABI、依赖与隔离仍UNKNOWN。旧源码仅204行摘录可比，177同号、27偏移4行相同，未形成完整旧新diff。见[实际查验卡](trials/RR-HOST-H11-ACTUAL.md)和私有ROOT-H11-ACTUAL-VERIFICATION.json。试用见[本地查验卡](trials/RR-HOST-H11-PM-REVIEW.md)，最终绑定见私有ROOT-H11-LOCAL-VERIFICATION.json。[环境准入合同](planning/RR-HOST-ADMISSION-02.md)已完成本地整理、独审和root核对，按活动Home的facts与owner-store分支列六门条件和两条环境路线。实际环境路线保持待定，原体验合同授权与前置门沿用，增量范围另批。查验见[合同卡](trials/RR-HOST-ADMISSION-02.md)和私有ROOT-ADMISSION-02-VERIFICATION.json。下一[类型化状态观察](planning/RR-HOST-STATE-SELECT-01.md)设计复审通过，首版14项替身测试通过后代码独审发现关闭失败时facts元数据提前发布的阻断，已最小修复；新增回归先RED后相关Guest4项GREEN，局部代码复审通过。[具名提案](planning/RR-HOST-STATE-SELECT-ACTUAL-PROPOSAL.md)与默认禁用模板静态审核、root来源复核均通过，本地准备完成。查验见[试用卡](trials/RR-HOST-STATE-SELECT.md)和私有ROOT-STATE-LOCAL-VERIFICATION.json，真实新facts范围经明确批准与独立PREEXEC后，单次读取成功，实际753字节、11目录初开/1文件、close_failures=0，CANDIDATE_OBSERVED且candidate_verified=false。实际证据独审、结果分析与root复核已通过，许可已消费。见[实际查验卡](trials/RR-HOST-STATE-SELECT-ACTUAL.md)和私有ROOT-STATE-ACTUAL-VERIFICATION.json。候选目录身份、cfg、解释器ABI和依赖可用性仍待相应证据。下一[目录与cfg观察工具](planning/RR-HOST-GENERATION-CFG-01.md)的解析R2设计已通过独审，本地实现已冻结，14项替身测试通过，41份来源与日志已核对。2026-11-07复用原代理完成代码独审，必要独立探针通过，祖先读取阶段消失保持UNKNOWN且不读cfg，时间戳越界在文件读取前拒绝并关闭全部目录。默认禁用模板和[具名提案](planning/RR-HOST-GENERATION-CFG-ACTUAL-PROPOSAL.md)静态独审、root最终绑定均通过，本地准备完成。三产物纯字节重构一致，187产品源摘要保持；未重跑历史14项或产品全量。见[本地试用卡](trials/RR-HOST-GENERATION-CFG.md)与私有ROOT-CFG-LOCAL-VERIFICATION.json。真实cfg单次范围已获明确批准，并通过独立PREEXEC后单次读取成功。实际186字节、9目录初开/1文件、关闭失败0，CFG_OBSERVED；version_info=3.14.9、include-system-site-packages=false，major/minor线索3.14。本次许可已消费，实际证据独审、结果分析及root最终核对已完成，22份原件和19份分析输入匹配，见[实际查验卡](trials/RR-HOST-GENERATION-CFG-ACTUAL.md)及私有ROOT-CFG-ACTUAL-VERIFICATION.json。[有终点环境准备](planning/RR-HOST-REUSE-FEASIBILITY-PREP-01.md)已完成本地[路线方案](planning/RR-HOST-REUSE-FEASIBILITY-PLAN.md)、[查验卡](trials/RR-HOST-REUSE-FEASIBILITY-PREP.md)、独立静态审核及root最终核对，12份具名输入匹配。用户已明确选择B准备新建隔离环境，当前进入[独立环境构建准备](planning/RR-HOST-ISOLATED-BUILD-PREP-01.md)。本地[构建规格](planning/RR-HOST-ISOLATED-BUILD-SPEC.md)与[查验卡](trials/RR-HOST-ISOLATED-BUILD-PREP.md)已通过独立静态审核及root核对，9份具名输入匹配；来源、锁、入口及预算未封闭，规格不可执行。下一[构建材料工具](planning/RR-HOST-BUILD-MATERIALS-01.md)首轮设计独审指出ASCII字段语法与超预算hash门缺口，原件保留后R2已收紧并复审通过，root核12份绑定匹配。纯字节内核已冻结，最新9项合成测试通过，合成demo正常退出且保持MATERIALS_INCOMPLETE；43份冻结来源、独立代码审核与3组独立边界探针均通过，root最终核53份审核绑定及原日志匹配，见[试用卡](trials/RR-HOST-BUILD-MATERIALS.md)和私有ROOT-MATERIALS-KERNEL-VERIFICATION.json。可输出受限声明摘要与缺项，不能提升为可安装结论。下一[具名采集准备](planning/RR-HOST-BUILD-MATERIALS-CAPTURE-01.md)设计已通过独审，候选12项本地测试通过；首轮独立代码审以3组反例确认无版本依赖误拒、初开未登记FD关闭状态错误、采样计数关系不足，结论CHANGES_REQUIRED。原候选和失败原件保留后，R2三项修复已通过局部回归、11项相关回归及原独立反例复跑，代码复审通过；root核145来源与153审核绑定匹配。默认禁用模板及[具名提案](planning/RR-HOST-BUILD-MATERIALS-CAPTURE-ACTUAL-PROPOSAL.md)最终静态审核、root本地最终收证均通过，见[采集器试用卡](trials/RR-HOST-BUILD-MATERIALS-CAPTURE.md)和私有ROOT-CAPTURE-LOCAL-VERIFICATION.json。用户紧接具名范围询问回复“继续吧”，独立授权语境审核确认仅批准该三对象单次范围；fresh许可及独立PREEXEC通过后已单次采集三声明成功：6目录/3文件/3read，请求返回1298840字节，关闭失败0，MATERIALS_CAPTURED且MATERIALS_INCOMPLETE。实际证据独审、分析/[实际查验卡](trials/RR-HOST-BUILD-MATERIALS-CAPTURE-ACTUAL.md)补充静态审核与root最终绑定均通过，26份原件和7份分析输入匹配，私有ROOT-CAPTURE-ACTUAL-VERIFICATION.json保存最终证据，许可已消费。[来源输入契约](planning/RR-HOST-SOURCE-INPUT-CONTRACT-01.md)及[可填写清单/资料卡](planning/RR-HOST-SOURCE-INPUTS.md)已完成独立静态审核和root核对，7份具名输入匹配。下一需固定完整Hermes来源实物或其快照准备方向，以及Python构建与完整依赖输入；不再追加零散文件探测，材料未齐停止安装。已观察项目Python约束>=3.11,<3.15、构建后端setuptools.build_meta；46运行依赖未被当前子集提取，uv328仅计数、pm语义未证。完整Hermes来源/Python构建/依赖闭包仍缺，不再扩大零散读取。安装、下载、部署和模型权限未扩大。cfg字段只提供配置线索，实际解释器ABI、依赖和完整隔离仍UNKNOWN。观察上下文为所属安装Home，未来隔离Home仍待准入证据；B路线仅进入本地准备。

1. 按[体验卡](trials/ROLEPLAY-RECALL-EXPERIENCE.md)提供少量脱敏观察，并注明实际安装版本；历史安装体验不能验收新包，未观察项保持未观察。
2. 真实Hermes验收先明确独立环境准备范围，补齐启动依赖、数据隔离、工具/MCP关闭及五次实际请求上限证据；原专项授权不允许修补Host绕过，也不自动覆盖新包。
3. 同义改写先固定独立正反案例与策略合同，再考虑可泛化改进；不以地点词表、修改预期或降低阈值补分。
4. 若确需“只忘一段、以后继续”，先决定[遗忘来源语义](planning/RR-FORGET-SOURCE-DESIGN.md)；当前保留既有来源封锁，不改Schema或放宽拒绝。

[当前修改版源码快照准备](planning/RR-HOST-SOURCE-SNAPSHOT-PREP-01.md)已完成本地设计、两项独审问题修复及R3静态审核；root复核8个文档链接、输入与保存副本，180份本轮记录的Python文件和用户脚本摘要未变。该180份清单是本片防误改范围，不替代历史187份源/fixture全量绑定。设计SHA `11968f34ba6da197296f2acbaaf1417c495aecda0e5884b2649189e923e467c7`，独审 `74b472ca…`，私有 `rr-host-source-snapshot-prep-01/ROOT-SNAPSHOT-PREP-VERIFICATION.json`。已固定metadata-only候选规则，不要求用户预先知道目录全集；该设计片未执行测试或读取Host，未取得完整源码。后续先做该具体政策的本地合成内核，不把名称清单当源码正文、依赖闭包或可构建证明。

用户随后明确选择“保留当前Host修改版”，源码准备方向现已确定；这不等于已取得不可变源码身份，也不新增Host快照、Windows原文保存、网络或安装权限。已冻设计中的PROPOSED为选择前记录，规则与批准边界不变。答复原件见私有 `rr-host-source-snapshot-prep-01/USER-SOURCE-DIRECTION.json`；具体metadata内核按该方向继续本地实施。

[metadata清单内核](planning/RR-HOST-SOURCE-CATALOG-01.md)已完成本地实现及独审：首版两族五个实际反例已修复，12项合成测试通过，原五反例独立复验通过，并额外核定DEADLINE/空rows和关闭token恰为[2,1]。当前源码 `30df15eb…`、24项R2 manifest `e6a9cb74…`、独审 `3feec27d…`，42份旧原件保留。root复核原流/来源/5文档链接、180份本轮Python和用户脚本摘要未变，未重复测试；回执为私有 `rr-host-source-catalog-01/ROOT-CATALOG-VERIFICATION.json`。试用见[纯合成试用卡](trials/RR-HOST-SOURCE-CATALOG.md)。只证明有界metadata内核及codec，不含OS/Host适配、真实名称清单或源码正文；完整来源/安装准备仍未证明。下一[适配准备片](planning/RR-HOST-SOURCE-CATALOG-ADAPTER-01.md)先闭合真实IO/身份、传输和单次默认禁用门，仍不得读取Host。

[清单适配设计](planning/RR-HOST-SOURCE-CATALOG-ADAPTER-DESIGN.md)及本地代码已完成分层独审：OS/期限/资源问题由R2的12项替身测试与四反例复验闭环；最后Store接口缺口已由R3的15项合成测试、6组独立内存检查闭环，真实继承read/allowed/start/guard/write逻辑使用Native/OS/Transport替身，旧base白名单与拒绝语义不变。当前R3 manifest `2f404ce7…`、独审 `fccb53aa…`，receiver `67bcf3cb…`、invoker `5da790e2…`、Guest `ed4ed79b…`；root回执 `ROOT-ADAPTER-R3-VERIFICATION.json` 核31当前/50保存/15原流/三artifact、180份本片Python和用户脚本未变。试用见[Store集成卡](trials/RR-HOST-SOURCE-CATALOG-ADAPTER-R3.md)。结论仅覆盖本地mock/内存接入，真实Host、名称披露、正文、模型、安装均未执行；[最终单次只读提案](planning/RR-HOST-SOURCE-CATALOG-ACTUAL-PROPOSAL.md)及两份默认None模板已按当前SHA重绑并经独审 `eb8ed663…` 通过，root回执 `ROOT-CATALOG-LOCAL-PREPARATION-VERIFICATION.json` 核10输入/5产物/15审核绑定、8保存件、五字段None及无live许可/调用标记。本地准备收口后，用户针对该具名问题回复“进行真实 host 测试吧，”；已按提案9731范围登记单次元数据/未知名称保存批准，生成新AUTH8/permit9和仅两数据字段派生的inner，PREEXEC通过后已实际单次执行并消费许可：Ubuntu运行状态确认，target退出2、stdout398B/stderr0，Transport报TRANSPORT_NONZERO/complete=false；该原流未保存，源码清单NOT_OBTAINED、Guest具体原因/metadata计数/是否根访问均NOT_PROVEN。实际独审034a176f及附录c1f54d93、root ROOT-CATALOG-ACTUAL-VERIFICATION.json核23原件/17分析输入闭环，Host cleanup仍NOT_PROVEN，未重试。该批准不含源码正文、Hermes启动、模型、安装或发送。下一按[负面帧本地修复任务](planning/RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME-01.md)处理已证Transport/receiver接口，旧许可不能复用。首版问题、限额中断及所有旧正式审件均保留。

2026-11-09负面帧本地修复已完成R2代码独审。11项局部测试及5项独立观测通过，实际Transport控制流配FakePopen/流/时钟与真实Store内存替身已验证，合法exit2负帧只保存UNKNOWN诊断。首版读取次数下界问题已修复，UTC保格式/时区、期限依monotonic。当前manifest d69c3a6b、独审1ce7f2b0、receiver b88f5a41/invoker a161a77b；root回执ROOT-NEGATIVE-LOCAL-VERIFICATION.json核33当前/46保存/11原流/5观测、旧实际23原件与180本片Python/用户脚本未变。[新具名单次提案](planning/RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME-ACTUAL-PROPOSAL.md)与两份默认禁用模板已完成静态审核d1ad3354，root回执ROOT-NEGATIVE-PREPARATION-VERIFICATION.json核14输入/6产物/12审核绑定、五字段None及无新许可/调用标记。用户对新ff2f提案问题回复“继续吧”后，该次许可经PREEXEC4d8997d4核准并实际单次执行c69632，现已消费。严格负面帧已保存并独审56034572及附录63e1adea通过，结果为UNKNOWN/NAME_REJECTED，kernel_report为空、目录清单NOT_OBTAINED；具体名称/非法形式未输出。探针报告stat14263、fstat14323、open26、scandir22、next704、close_fd26、close_iterator22、API异常0、peak_units11及受管资源关闭完成/close失败0，不能把next当逻辑entries或预算单位当全局FD峰值。root回执ROOT-NEGATIVE-ACTUAL-VERIFICATION.json核26原件/22分析输入/31实际审核与8附录绑定，Host全局清理仍NOT_PROVEN。新旧398B等长不能证明同一内容。旧实际398B内容、Guest具体原因与源码清单仍未知。入口及试用见[负面帧任务](planning/RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME-01.md)和[本地试用卡](trials/RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME.md)。

## 历史

历史状态与验证原件保留在原文件中并标记 `HISTORICAL`，不在此复制。
