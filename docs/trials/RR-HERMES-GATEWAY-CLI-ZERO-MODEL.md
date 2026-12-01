# 正常 Gateway 与 CLI 零模型试用卡

当前能力与验收结论见 [STATUS](../STATUS.md)。本卡验证隔离 Profile 的正常输入入口和退出。

## 怎样亲手核验

在私有证据目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01` 核对 `GATEWAY-CLI-RUNTIME-V33-MANIFEST.json` 和独审意见。单次入口为 `run_gateway_cli_runtime_v33.py`。已有 `GATEWAY-CLI-RUNTIME-V33-ACTUAL.started` 时收取该次原件。

检查 terminal 的 `normal_cli_ready`、`own_children_cleanup` 与两个真实 worker 回执。Gateway 身份必须由本轮 PID、PeerUID、Profile、authority epoch 和实际 loopback 端点共同核对。CLI 需要完成 `runtime.describe` 和 `session.create` 的真实 ACK，进入真实 PTY 输入界面，再通过 `/quit` 正常退出。

检查 Gateway READY 时渠道、MCP 活跃及连接中集合为空。cron homes 全部位于本轮 BASE，各任务集合为空。检查 `submit_attempts`、`tool_execution_attempts`、`model_http_attempts` 均为0，业务计数前后均为 `[2,1,1,2]` 且逻辑指纹相同。

本片 CLI 显式使用测试地址 `http://127.0.0.1:18765/v1`、provider `custom` 和 model `rr-zero-model`。回环控制端点另行绑定，模型 HTTP 传输受 guard 拒绝。本片不提交普通提问。

## 能观察到什么

正常启动的本轮独立 Gateway、经过官方鉴权的会话创建、CLI 输入就绪、正常退出及本轮资源清理，均须由真实原件和独审确认。

## 证据边界

局测证明局部约束和验收判断。真实闭环成功后，模型回答、角色扮演体验与回忆自然度仍需后续实际测试。配置保留 `life_engine` memory 与 `cli.expose_on_path=false`，工具注册是否存在由正常 Hermes 决定，执行计数单独核验。

## 环境初始化适配核验

固定 Hermes bootstrap 源码的环境内存初始化适配使用 `run_gateway_cli_runtime_v33.py`，源码清单为 `GATEWAY-CLI-RUNTIME-V33-MANIFEST.json`，单次原件前缀 `GATEWAY-CLI-RUNTIME-V33-ACTUAL`。已有同名前缀 marker 时先收该次结果。

在两个 worker 的 `bootstrap_environ` 中核对 `source_verified`、`installed`、`environ_binding_verified`，以及单次 NULL_HANDLE 与两个固定符号计数。`getenv_calls` 和 `cast_calls` 反映正常环境更新所需调用。环境值与内存地址保留在本进程内部，报告只保存核验布尔和计数。

随后继续核对本卡的真实 Gateway 身份、会话 ACK、零动作计数、业务指纹与正常退出。初始化适配局测通过仍需真实闭环验收。

## 真实 venv 入口核验

V5 使用已安装94dee venv中的真实 Python。公开前缀探针原件为 `KNOWN-VENV-PREFIX-ACTUAL`。检查两个 worker 的 `known_venv.process_verified`，确认实际解释器、prefix/baseprefix和已知依赖目录符合固定清单。数据 Profile 仍由本轮隔离配置选择。

正常 PM 依赖激活保留官方逻辑。缺少committed选择时，真实venv按官方分支保留自身packages。恢复输入必须真实缺失，出现pending输入则保留原件并停止该次试验。失败帧可核 `exception_type`、`system_exit_code` 和最多两层安全来源栈。

## 可选程序 manifest 核验

V6 的 `optional_manifest` 应显示 `checks == missing`、`missing >= 2`、`content_reads == 0`。两个固定程序 manifest 的真实缺失元数据保存在 `OPTIONAL-PAYLOAD-MANIFEST-METADATA.stdout.bin`。适配只还原真实缺失时的正常 ENOENT，官方 PM 决定后续分支。

完整激活控制流的本地回归已覆盖两个缺失读取与真实venv前提下的正常返回。实际Gateway启动和CLI输入就绪仍须检查本卡要求的全部真实回执。

## 正常 malloc 启动设置核验

两个真实子进程exec前传入固定公开清环境与官方默认 `MALLOC_ARENA_MAX=4`。在 `malloc_launch` 核对 `source_verified`、`clean_exec_environment` 为真，`ffi_call_attempts` 为0。Gateway的 `function_observed`、`official_exec_setting_skip` 必须为真，`launch_environment_reads` 至少1。CLI使用真实fast入口时，按 `function_observed` 区分实际执行路径；值为假时，NULL、符号和启动环境读取计数须全为0，值为真时继续核官方skip及真实环境读取。环境原文只在内存处理。

本地回归使用合成 libc 和内存文件系统核完整官方函数顺序。真实输入就绪与零模型结论须由本卡全部真实回执共同验收。

## 正常系统环境探测核验

V8保留官方容器及WSL检测逻辑，三个固定OS元数据文件读取限于每次64KiB，原文仅在内存处理。在两个worker的 `runtime_proc` 核对 `source_verified` 为真、`cap_exceeded` 为0。`bounded_reads` 和 `bytes_read` 记录实际读取，官方缓存或短路允许读取次数变化。

若出现 `RUNTIME_PROC_READ_CAP`，保留该次真实原件后根据文件实际规模调整限额。输入就绪仍以会话ACK、PTY、正常退出和全部本卡回执为准。

## 子进程退出诊断

V9保存 `gateway_returncode_before_cleanup`、`gateway_returncode` 及对应CLI字段。前者反映清理前已取得的退出码，后者记录清理后真实结果，未启动的子进程为 `null`。空输出和缺失诊断帧须连同退出码核验。

V8的审计回调重入已由V9的事件前置判定修复，新增真实Python审计回调子进程合成回归。实际闭环仍按具名原件验收。

## PID1服务环境探测

V10增加官方 `_s6_running` 对 `/proc/1/comm` 的正常只读探测。此路径与原容器/WSL探测共用有界读取，内容仅RAM。实际回执核对 `runtime_proc.cap_exceeded == 0`，随后继续核完整就绪、会话、退出证据。此适配没有执行服务管理命令。

## 进程身份元数据核验

V11保留官方PID复用保护，固定 `_get_process_start_time` 读取对应正PID的 `/proc/{pid}/stat`，有界字节只在RAM供官方解析。未执行进程管理动作。核验 `runtime_proc.cap_exceeded == 0` 后继续本卡完整就绪与退出回执。

## 持久锁与重试核验

V12保留官方持久 `gateway.lock` inode，并通过官方严格锁探测确认空闲，随后由正常reserve取得本轮所有权。Gateway回执核对 `persistent_lock_checked` 为真、`runtime_lock_active` 为假。

`own_children_cleanup` 反映子进程退出，`runtime_files_after_cleanup` 单列本轮Profile四个运行文件元数据。正常持久lock保留可供重试，PID/socket等残留须依据真实证据另行处理。

V13兼容实际Python3.14 `Path.read_bytes` 的无缓冲只读参数。已知真实venv中7项合成回归通过，真实就绪仍须核全部回执。

V14保留官方psutil对PID/TID的Tgid判断，仅提供对应普通 `/proc/{pid}/status` 元数据的有界真实只读。实际3.14的9项合成回归通过，真实闭环仍核本卡全部回执。

V14首次实际前已将psutil源验证移到原SITE守卫验证启用后。在 `runtime_proc` 核对 `pid_source_verified` 为真。原Site守卫的禁用拒绝与启用后正常读取已有组合回归，所有实际验收以最新清单SHA为准。

V15保留官方实时命令行身份判定，仅准本轮worker自身和已证明归属的Gateway PID，真实字节仅RAM。controller在验证后传入该PID，其他进程命令行继续拒绝。真实3.14中10项合成回归通过，身份匹配与输入就绪仍需实际回执。

V16兼容官方启动对本轮隔离默认根的secret scope构造，仅在其 `.env`、`.op.env` 真实缺失时恢复ENOENT。存在凭据仍拒绝，内容读取为0，元数据证据见 `SECRET-HOMES-V16-STATIC-METADATA.stdout.bin`。4项合成回归通过，实际仍核完整闭环回执。

V17为正常启动显式配置256次缺失元数据检查预算，adapter默认16保留。核对worker的 `missing_dotenv.configured_limit == 256`、`denials == 0`、`checks == missing <= 256`、`content_reads == 0`。真实审计回调合成回归证明按open计数及超预算拒绝，真实就绪仍以完整回执为准。

V18在 `store_open_failures` 展示SessionDB缓存捕获的真实异常类型、固定公开拒绝码及公开源码帧。该诊断保留官方异常处理和全部权限，异常消息、SQL与局部值不导出；输入就绪仍需完整实际闭环。

V19支持官方SQLite WAL环境探测读取同一本进程mountinfo，保留最长挂载前缀解析和替换解码语义，未改变SQLite策略。11项合成回归通过，真实数据库打开与CLI就绪仍核实际回执。

V20支持正常隔离会话库FTS锁记录所需的进程起始tick读取，沿用有界真实stat字节和官方字段解析。FTS及Schema代码保持。真实3.14的12项合成回归通过，完整输入就绪仍由实际回执证明。

V21试用时核对实际回执的own_fd计数与cap_exceeded为0，并复核业务记录指纹和清理项。该适配让官方SQLite锁保护只枚举本测试进程FD元数据，保留其fstat/inode匹配。合成用例可在已知venv以-I -S -B执行test_own_fd_guard_v21.py，观察4项OK。该结果支持测试工具兼容性，完整CLI就绪与用户体验仍由真实回执验收。

V22沿同一有界FD枚举适配官方读连接池的FD余量检查，原实际计数与headroom判定由Hermes保留。复验test_own_fd_guard_v22.py可观察4项合成OK，完整CLI状态仍核真实回执。

V23复核时观察watchfiles_native的实际validated/initialized及watch_attempts为0，并查看controller_exception的公开类型、errno与源码行定位独立失败。可在已知venv以-I -S -B执行test_watchfiles_native_v23.py，预期4项合成OK。该用例使用fixture检验准入与拒绝行为，真实Native初始化、监听器就绪及CLI体验分别以实际回执为依据。RustNotify构造保持显式拒绝，试用过程只验证零模型正常启动。

V24复核时逐项观察httptools_native.modules中的parser与url_parser真实validated/initialized、attempts、returned_bytes、close_failures及read_window，并复核原watchfiles的watch_attempts。已知venv以-I -S -B运行test_httptools_native_v24.py预期3项合成OK，真实两项Native初始化及CLI就绪另核实际回执。此适配复用正常HTTP协议选择，不改变Host监听策略。

V25用正常classic首个真实render及正常会话ACK观察输入就绪，然后发送/quit与真实Enter键。测试prepare显式HERMES_NONINTERACTIVE=1采用官方自动化首启提示策略，保留TTY、memory和普通chat入口；此次不验首启询问体验。已知venv以-I -S -B运行test_classic_cli_progress_v25.py可观察5项合成OK。实际复核runtime_checkpoints、worker_partial_reports与本轮GATEWAY-CLI-RUNTIME-V25-CLI-UI.txt，before存在而after缺失时，业务不变性须保持未证明；partial只支持诊断，完整通过仍核正常退出的原报告。

V26的隔离零query试用显式使用不可认证的OPENAI_API_KEY占位值及18765回环测试端点，供官方提供者配置检测接受启动环境。该选择不证明模型可用；实际0模型连接/0submit、真实首个render、正常ACK和退出仍逐项核本轮回执。已知venv以-I -S -B运行test_classic_cli_progress_v26.py预期6项合成OK。占位值只在CLI prepare后设置，原冷启动环境检查与Gateway环境另核，Profile配置未写入该值。

## CLI进程身份核验

V27支持正常classic CLI注册所需的系统boot identity和进程出生时间读取。检查 `runtime_proc.source_verified`、`pid_source_verified` 为真及 `cap_exceeded` 为0。真实字节由固定官方代码解析，读取次数受官方缓存和入口路径影响。公开回执只保存计数，原始boot identity与进程stat留在内存。

knownvenv3.14的13项metadata及4项malloc合成回归覆盖原拒绝断言、真实字段解析和fast入口receipt初始值。实际输入render、会话ACK、正常退出与业务postcheck须按本卡主流程检查真实回执。

## 本轮状态登记的原子写入核验

V28在 `atomic_metadata` 核对 `source_verified` 及实际 `fd_mode_checks`、`owner_restore_checks`。官方原子写入持有的临时文件fd须绑定本轮BASE内普通本UID文件，相同uid/gid的元数据恢复也须绑定实际官方调用帧。用户可按主流程运行单次入口，查看登记阶段是否继续推进，再核CLI输入、ACK和退出。

真实venv的3项合成回归覆盖完整官方写入函数、真实FD审计事件、拒绝分支及组合绑定。普通登记兼容仍需本轮实际回执证明；模型回答与角色回忆自然度见后续体验验收。

## 提供者导入的字符集依赖核验

V29检查 `charset_native.modules` 中 `charset_normalizer.cd` 与 `charset_normalizer.md` 的实际 `attempts`、`validated`、`initialized`、`read_window` 和 `close_failures`。每项精确输入独立核验；已实际请求的Native须验证并完成初始化，读取窗口须关闭。未请求的依赖保留相应实际状态。

两项Native分别用于正常requests导入链的编码检测。局部3项合成回归覆盖输入独立性、部分初始化等待、原拒绝委托和组合绑定。Models.dev模块导入的源码观察无顶层fetch调用，后续真实网络行为仍按本轮传输计数验收。模型提供者可用性和角色回忆自然度由后续实际体验证明。

## 输入就绪前退出的诊断

V30查看 `entry_exit_code`、公开partial计数和本轮 `CLI-UI.txt`。四项零动作计数失败使用 `RUNTIME_ZERO_MODEL_CONTRACT_FAILED`；计数全为0且Hermes入口非零退出使用 `RUNTIME_ENTRY_EXIT_NONZERO`。真实输入、ACK和正常退出仍按主验收流程核验。

UI片段先滤除完整的本工具结构化诊断，再保留末4096字符真实界面与产品错误，原公开partial报告单独保存。已经被历史4K截断丢失的前文须由下一次真实尝试采集。局部3项诊断fixture回归已覆盖这一边界。

## Gateway握手公开诊断

V31检查 `handshake_diagnostics.source_verified` 和 `failures` 中真实HTTP状态、公开loopback端点、protocol/ticket presence布尔。正常票据由官方同UID控制通道取得并在内存使用。headers、票据与响应body保留在本进程内部，公开错误code无法证明时为None。

本轮 `GATEWAY-PUBLIC.txt` 对有界内存输入先筛固定公开事件，最后保留最多4KiB startup/upgrade映射，包含已知WebSocket支持告警和脱query的 `/api/ws` HTTP状态。文件标记为公开事件选取，完整日志内容另无推断。局部4项诊断fixture回归覆盖原异常保留和敏感变量排除，真实握手原因以本轮实际HTTP状态与公开事件为依据。

## ASGI内部异常公开位置

V32在本轮terminal的 `gateway_asgi_tracebacks` 中查看ASGI日志段的公开相对source、function、line及exception type。policy code仅在完整匹配既有公开拒绝码时提供，其他错误正文保留为空。先核 `complete`、`frames_truncated`、`sections_truncated`，再依据真实来源定位所需修复。

选择范围由固定ASGI exception marker界定，每段最多16帧、总共8段，原log只在有界内存处理。3项合成回归覆盖来源选择、链顺序、隐私边界和截断标记；真实500原因必须由本轮实际日志证明。

## Pydantic Rust依赖核验

V33在 `pydantic_core_native.modules` 核对 `pydantic_core._pydantic_core` 的实际验证、初始化、读取字节、窗口关闭和 `configured_read_cap`。本项为已核4768720字节输入，使用独立8MiB有界预算，公开类由真实依赖提供。

4项合成回归覆盖exact输入、公开类身份、未知与变化输入拒绝、原policy和派生默认4MiB边界、本项8MiB精确读取及组合绑定。真实Rust初始化、ASGI握手与CLI正常输入仍由本轮实际原件证明。

## 强制结束前的依赖进度与具名残留恢复

V34按主流程执行单次固定入口后，先查看 `handshake_diagnostics.failures` 的真实 `exception_type`、`status_code` 和 `observed_elapsed_ms`。计时覆盖首次连接和await恢复，正常await控制流不记失败。异常正文、header、ticket和body留在内存。

在 `runtime_checkpoints` 核对 `pydantic_verify_enter`、`pydantic_verify_done`、`pydantic_init_done` 的实际到达情况，关联 `native_import_phase` 与实时 `pydantic_core_native` 字段。缺少后续事件时对应阶段保持未证明。三事件各最多一次，原32事件总限额与4096字节单项上限保留。

V33死进程遗留仅在固定PID已死、原持久锁空闲、两文件摘要和BASE内本UIDsocket均fresh核验后交官方正常reserve/bind恢复。检查 `known_stale_runtime_verified` 仅代表预检证据，官方实际恢复与本轮正常退出仍核真实原件。原lock inode保留；harness不删除残留文件。未知残留、变化输入和活动锁仍会拒绝。

已知venv的12项fixture回归覆盖TimeoutError真实耗时、成功await无误报、原InvalidStatus隐私字段、Pydantic阶段只在实际完成时产生、序列化/controller接线，以及死PID/变化输入/未知集合/活动锁拒绝。用户亲手验收仍需观察真实输入界面、会话ACK、/quit与业务after；模型回答和角色回忆自然度需要后续体验证据。

## 本轮连接等待预算

V35固定入口为私有 `run_gateway_cli_runtime_v35.py`，先完成独审，再由主窗口指定的唯一测试执行者运行一次。查看本轮 `CLI-UI.txt` 中首次真实输入界面、`runtime.describe` 与 `session.create` ACK、控制器发送的 `/quit`、正常退出及业务前后指纹。当前能力仍以 [STATUS](../STATUS.md) 为准。

本轮测试在已核官方 `connect_gateway` 第373行调用正常公开 `websockets.connect` API时，将该次 `open_timeout=10` 显式设为60秒。调用须来自固定源码帧，目标须为已验证本轮Gateway的 `127.0.0.1` 动态端口和 `/api/ws`，票据、protocol、`max_size`、`proxy=None` 及原异常语义保持。控制器CLI等待为90秒，官方 `GatewayConnection.start` 已有默认90秒，外层总预算仍为350秒。可在 `handshake_diagnostics.test_open_timeout_seconds` 核对实际是否到达这项适配。

真实3.14解释器的17项fixture覆盖本轮等待调用、未知端点与来源拒绝、其他调用原预算、正常API参数对象及原异常cause、死PID集合与旧诊断/native回归。本次具名残留绑定上一轮V34的PID70702及fresh文件摘要，官方正常reserve/bind处理残留。harness文件删除数为0。真实终态中仍需逐项确认初始化、ACK、输入、退出及业务after。

这项测试预算调整支持观察启动链是否能继续推进。官方10秒预算的默认体验、超时的根本性能原因、真实模型回答与角色回忆自然度均待相应实际证据。

## SITE准入后的连接源码核验

V35实际在 `PREFLIGHT / SITE_NOT_VERIFIED` 退出，Hermes入口尚未执行，60秒连接预算尚未到达。V36固定入口为私有 `run_gateway_cli_runtime_v36.py`，按相同独审与唯一测试执行流程运行一次，再观察本卡列明的真实输入、ACK、`/quit`、业务after及退出。

V36把新增websockets源码核验安排在既有 `runtime_precheck` 的 `root_snapshot → SITE enabled → psutil源码核验` 之后、正常连接之前。固定source/hash/code proof继续核验，SITE原拒绝与其余等待预算保持。用户可核本轮实际终态中的失败阶段、公开握手字段及完整验收项，确认启动是否越过原预检失败。

真实3.14的23项局部fixture包含6项原SITE门组合，覆盖V35真实prepare拒绝的本地复现、V36新helper完整安装与prepare、原root_snapshot正常启用后才读取、提前调用拒绝、变化祖先拒绝、变化源码摘要拒绝及派生旧guard字节一致。组合使用临时文件、OS身份与来源fixture，真实Host的后续运行结果仍由本轮actual证明。上一轮所属残留集合继续fresh核验并交官方恢复。

## RPC方法与服务器已处理异常

V36真实取得 `runtime.describe` ACK，之后UI显示 `request_failed`。当时观测项不足以确定失败方法。V37固定入口为私有 `run_gateway_cli_runtime_v37.py`，完成独审后由指定唯一测试执行者运行一次，按本卡原流程查看输入、ACK、`/quit` 与业务after。

本轮在 `runtime_checkpoints` 中查看 `rpc_call_started`、`rpc_call_ack`、`rpc_call_error` 的 `rpc_event`。公开方法固定覆盖现有启动路径的 `runtime.describe`、`session.create`、`session.resume`。未知方法显示 `OTHER` 并提供可验证的公开caller位置，存在其他方法时仍需相应来源证据。错误只公开数字RPC code、异常类型及完整匹配的既有policy code，参数、ticket、response body、自由message及error data留在RAM。

服务器在固定已核源码的legacy dispatch catch与WebSocket dispatch catch记录 `rpc_server_handled_error`，含最多8个既有公开source frame及截断标记。原handled响应与客户端原异常保留。最多记录16项RPC诊断事件，达到上限后标记 `rpc_diagnostics_truncated` 并停止新增，结果和异常继续正常传递。原32项checkpoint及单项4096字节上限保持。

真实3.14的28项局部fixture包含本轮5项诊断回归，覆盖原客户端RPC函数、两条原服务器catch路径、成功await无误报、响应与异常对象保持、诊断截断后结果与异常保持、未知方法及参数隐私、公开caller位置、真实serializer与controller接线。源码匹配、权限、native准入及60/90/350秒预算保持。真实失败RPC及其原因仍以本轮actual为依据。

## 会话启动的只读Git元数据

V37实际确认 `session.create` 返回 `GatewayRPCError / -32603`，服务器异常到达 `_user_safe_directories`。其具体拒绝code当时缺失，`outbound_rejected=1` 的来源仍未归因。必要源码及本地原函数组合确认，默认safe-directory请求会被旧 `BOOT_GIT_RUN` 以 `BOOT_GIT_REQUEST_REJECTED` 拒绝，尚未到Popen。这项本地定位与V37实际原件分别保留。

V38固定入口为私有 `run_gateway_cli_runtime_v38.py`，按独审和唯一实际测试流程运行一次。查看 `git_metadata_probe_completed`、`git_metadata_probe` 的真实命令类别、exit code、字节计数、超时、输出限额及子进程关闭，再核RPC ACK、真实输入、`/quit` 和业务after。

本轮仅在固定官方 `git_probe.run_git` 来源与本轮BASE内允许两条只读命令，通过 `bounded_git_probe` 既有公开 `env` 参数提供隔离清Git环境，保留官方branch与short-HEAD回退处理。真实Git使用固定 `/usr/bin/git`、固定BASE cwd、隔离HOME与禁系统/global配置、hooks、fsmonitor、凭据helper和Git网络协议的环境。有界capture复用既有实现，采用调用原1.5秒预算、128字节stdout及4096字节stderr上限、独立进程组与关闭核验，最多8次。stderr继续作为真实CompletedProcess字段传递，公开回执仅保留计数。未知argv、来源、cwd及其他BOOT/子进程请求保持拒绝。

真实3.14的34项局部fixture含6项本轮回归。临时Git仓库实际验证正常branch和detached HEAD回退，原safe-directory/BOOT请求实际在Popen前拒绝；真实OS进程验证返回码、双流、timeout、输出cap和所属子进程关闭。临时fixture的来源身份适配单列，真实BASE运行结果仍待actual。

后续outbound拒绝附公开source位置及脱敏目标分类，计数语义保持。该字段只能说明被拒事件，实际网络、模型调用及V37旧计数的具体原因仍以对应真实证据为准。

## Banner的程序安装戳读取

V38实际取得 `runtime.describe` 和 `session.create` 两项ACK，随后banner读取程序安装戳时遇到 `READ_OUTSIDE_ALLOWLIST`。必要官方源码定位到 `/home/hechao/.hermes/hermes-agent/install-stamp.json`，fresh观察确认该程序metadata真实存在，为本UID普通文件、权限0600、380字节。有限RAM读取确认SHA256为 `2d073d24b887ecebfef67d85b925c436e0b8b4b7a826db82df0d537c48a44099`，未保存内容或版本字段值。

V39固定入口为私有 `run_gateway_cli_runtime_v39.py`，按原独审与唯一实际测试流程运行。查看 `install_stamp_read` 的 `install_stamp` 中实际读取次数、字节数、`read_window=false`、`closed_streams` 与读取次数是否一致，再核首次真实输入、ACK、`/quit`、正常退出及业务after。

适配只在已核官方 `steward.read_install_stamp` 第189行、固定project root及文件处提供fresh元数据与摘要验证后的有界RAM文本流。原 `Path.read_text` 的UTF-8 BOM解码、JSON解析和返回映射保持。单次上限380字节、最多8次，准备阶段只核两份Host程序源码，安装戳内容到真实读取帧才读取。其他caller、写入、变化文件与链接继续拒绝；缺失文件和无效JSON保留官方原有空映射处理。生产源码、原SITE门、模型与网络拒绝保持。

真实3.14的39项局部fixture包含本轮5项组合回归，实际执行原 `Path.read_text`、`io.open`、JSON函数、SITE初始禁用到原root_snapshot正常启用、窗口与stream关闭、正反文件边界及serializer/controller绑定。本片fixture使用临时身份映射，真实banner与后续CLI闭环由本轮actual证明。旧outbound拒绝来源仍未归因。

## Gateway identity等待诊断

V39实际有worker的 `gateway_ready` checkpoint，控制器在45秒等待后仍未取得identity，CLI未启动。该ready事件没有独立时间字段，其保留的约21.206秒native字段属于Pydantic初始化，真实identity等待原因当时未记录。安装戳已实际读取2次共760字节，窗口及两条文本流已关闭。

V40入口为私有 `run_gateway_cli_runtime_v40.py`，worker继续使用V39冻结字节。独审通过后由指定唯一测试执行者运行一次，在terminal的 `gateway_readiness` 中查看attempt/reply/transient计数、最后probe阶段、公开异常类型/errno/已知policy code、公开reply state及elapsed。`checkpoint_first_seen_ms` 表示控制器首次从输出管道观察各事件的时间，事件产生时间由相应原件另证。

每次probe还记录pointer/direct类别与存在情况，并与已批准固定BASE/r短socket记录存在、类别及是否匹配。探测仍要求socket UID、`SO_PEERCRED` 所属新PID，以及返回后的完整Profile/runtime/API身份验证。worker ready事件继续作为进度证据。

本轮测试的Gateway identity等待设为120秒，CLI等待90秒、idle等待180秒，外层480秒、caller495秒。单次identify使用整体1秒deadline，在connect/send/每次recv前应用剩余预算，滴流也受该整体预算约束。原三类transient继续重试，其他异常保持原对象并立即返回失败。结果只保留公开摘要，response、ticket、原路径与异常自由message留在RAM。官方默认预算体验与此前超时的根本原因仍待证明。

真实3.14的46项局部fixture包含本轮7项，覆盖真实临时UNIX direct/pointer identity及peer拒绝、完整Profile拒绝、transient与未知异常语义、超时、未知reply隐私、ready事件缺identity继续失败、路径边界、真实滴流单次deadline及预算/source绑定。真实本轮Gateway与CLI闭环仍按actual核验。

## 原生WebSocket握手的分阶段观察

V40实际取得Gateway identity，CLI对本轮回环API端口等待约60.063秒后超时，无HTTP status及RPC ACK。原ASGI异常段为空，服务器是否接收和处理请求仍待证据。V41入口为私有 `run_gateway_cli_runtime_v41.py`，独审后由指定唯一测试执行者运行一次，原等待预算保持。

在 `handshake_stage` 中依次核对客户端control peer的预期PID匹配布尔与正常connect目标类别，以及服务器 `SERVER_HTTP_BYTES`、`ASGI_REQUEST`、原生gate、redeem前后、authority绑定、handle_ws及accept前后。每个阶段仅首次记录，最多16项。HTTP事件只在固定已核Uvicorn源码及本轮API端口记录字节数与回环类别，读取参数、header、ticket及body仍由原程序处理。PID匹配仅作观察，原Auth与完整身份门保持。

Gateway ready后登记一次loop观察器，在1、10、30、60秒各安排一次本进程loop callback，记录实际loop elapsed，期间不新增探针请求。`handshake_stage.elapsed_ms` 从各worker自己的观察器安装时刻起算，CLI与Gateway两个进程不能直接用此数值拼共同时间线。控制器首次看到checkpoint另有输出管道观测延迟。未到达的事件保持未观察。

新观察器用一个 `f_code` 集合过滤dispatcher并委托既有trace。Managed HTTP源码验证位于原SITE启用后的阶段，原权限、Native、Origin、ticket、返回值及异常语义保持。局部纯函数fixture中，旧链安装但未prepare、其余source proof未准备时，20000次调用关闭trace约0.659毫秒，启用约82.513毫秒。这组结果只量化该局部fixture的开销，真实超时根因仍未证明。

真实3.14的56项局部回归包含本片10项，覆盖原native route的正常及拒绝控制流、accept真实await、PID mismatch只记录且原control返回保持、own-port协议字节一次记录、未知帧委托、原SITE禁用拒绝与启用后验证、四次callback、合并checkpoint预算及connect参数/错误语义。完整真实握手因果仍需本轮actual原件。

## Authority到handler的四步定位

V41实际观察到Auth gate、redeem和authority绑定到达，随后到 `HANDLE_WS_BEGIN` 间隔约63.957秒，accept前后约7.186毫秒。loop的30秒和60秒callback延迟到约79.875秒才运行，支持该段存在阻塞。阻塞落在三个import与两个context enter组成的区间，具体单因仍待定位。

V42入口为私有 `run_gateway_cli_runtime_v42.py`。在原481与485行两端之间，仅增加482、483、484行的返回阶段。查看 `CONTRACT_IMPORT_RETURNED`、`WS_HANDLER_IMPORT_RETURNED`、`OWNER_SCOPE_IMPORT_RETURNED` 和 `HANDLE_WS_BEGIN` 的 `step_elapsed_ms`，分别对应session contract导入、WS handler导入、owner_scope导入及context enter。间隔包含原调用和工具观察开销。固定模块的present/initializing布尔帮助区分缓存状态，模块对象、配置与自由内容留在进程内。

必要源码确认WS模块顶层导入 `tui_gateway.server`，owner_scope本身也有条件导入，这些线索须结合实际分段时间判断。本轮延续正常冷启动与原Auth、Native、拒绝和等待预算。单次诊断阶段上限调整为18，原32项checkpoint及4096字节上限保持，局部合并fixture实际核13+18=31。

真实3.14的57项局部回归包含6项当前因果fixture，受控冷WS importer的30毫秒耗时被准确归入482→483，原native路径、拒绝、参数与返回值保持。该fixture验证定位机制，真实阻塞来源仍须V42实际原件证明。

## 自有stamp trace的当前帧过滤

V42实际将约65.424秒空档定位到正常 `tui_gateway.ws` 导入区间，其余两个import约1毫秒、context enter约3.47毫秒。工具源码检查发现，自有stamp trace在每个global事件回溯最多64层祖先，最后仍只接受当前stamp帧。

V43入口为私有 `run_gateway_cli_runtime_v43.py`。本片在该trace的祖先查找前先排除code proof不匹配的当前帧，随后原module、file与globals认证继续执行。`io.open` 所需的祖先认证、380字节输入pin、窗口关闭、原JSON解析与拒绝保持，其他trace、Host源码及等待预算保持。

六层原trace源码链的合成proof全部激活后，对24层深栈、20000次代表性函数调用实测，原链约379.475毫秒，优化后约240.031毫秒，二者均记录20026个global call事件，一般代码没有逐line事件。这组fixture未执行prepare，proof来自合成code object，真实Host导入和模型请求均未执行。结果确认局部工具开销及优化效果，真实65秒区间的改善仍待actual。

64项已完成的局部检查包含62项模块回归和2项激活链对照，覆盖当前stamp帧、原异常对象、相同code但foreign globals的拒识别，以及原 `io.open` 与祖先认证函数字节保持。额度恢复后核验了全部原流摘要及终态，复用了已通过结果。本轮仍按独审与唯一测试执行流程核真实阶段耗时、ACK、输入、`/quit` 和业务after。

## 官方版本stamp及单次HEAD核验

V43实际握手与两项ACK通过，随后banner版本查询进入live Git并被旧BOOT门拒绝。该次WS导入约48.55秒是单次观察。源码确认，版本查询原本优先读取同一程序安装戳，工具对第二个正常caller的读取拒绝被官方fallback捕获，继而转入Git。

V44入口为私有 `run_gateway_cli_runtime_v44.py`。同一380字节安装戳的fresh RAM布尔确认commit非零、机制合法、非light且source为git，原字段值及正文仍未保存。适配扩至已核 `version_info._stamp_version_info` 第135行，原解码、解析、版本对象、缓存及fallback继续由官方源码处理。

git来源stamp在原167行还会经 `_run_git` 第63行核当前HEAD。本轮只允许这条父子source/code/globals/line绑定、精确argv与kwargs的调用，通过原有清环境、有界capture执行固定 `/usr/bin/git -C <Host程序根> rev-parse HEAD`。子进程cwd仍固定本轮BASE，使用原3秒预算、128/4096字节双流上限、原binary及程序Git目录/config metadata pin和所属进程组关闭核验。公开回执命令类别为 `program_head`，只含真实rc、字节计数、超时、cap与cleanup。其他版本Git、通用gitconfig及未知caller继续走旧BOOT门。

查看stamp的窗口/stream关闭字段、`program_head` 真实回执，再核首次输入、`/quit`、正常退出和业务after。HEAD不匹配、无效stamp及捕获失败继续走官方原返回或fallback，版本字段保持原数据来源。真实3.14的71项局部回归中，新组合实际用临时Git仓库验证HEAD核验、原VersionInfo与缓存、mismatch返回None、malformed fallback、原steward读取和未知同argv caller拒绝。真实程序版本与最终CLI闭环仍由本轮actual证明。


## 官方origin及更新渠道的固定配置读取

V44实际完成两项ACK与真实HEAD核验，随后banner进入 `update_channel._tracks_official_origin` 第178行，固定程序仓库配置读取被现有门拒绝。V45入口为私有 `run_gateway_cli_runtime_v45.py`。源码显示配置中的显式channel可以跳过该读取，但本轮保持原配置及官方渠道选择流程。

必要路径确认为程序根的 `.git/config`，352字节，普通文件，`.git`为真实目录且没有commondir。fresh RAM检查仅保存metadata、摘要与形状布尔，确认没有credential/include节或带凭据URL形状，正文及origin值留在RAM。source-bound读取仅接受原函数第178行、原root/common及原 `utf-8-sig` 参数，核固定source/code/globals、文件及父目录身份、无链接、长度与摘要，再把有界内存流交回原解析器。未知caller、写入、指针路径及变更继续拒绝。

操作者核本轮 `origin_config` 的reads、bytes_read、closed_streams与read_window，再核首次输入、`/quit`、正常退出及业务after。每进程读取上限8，安装戳原8次上限保持。可选读取完成checkpoint遇原32项预算耗尽时只记录 `checkpoint_suppressed`，读取身份门继续执行，原业务返回保持。已有outbound拒绝字段继续保存，V44三次 `getaddrinfo` 的真实应用来源仍未归因。

真实3.14的77项局部回归含本片6项，验证原HTTPS/SSH origin、fork渠道、显式配置优先、未知caller/写入/commondir/hash/link拒绝、流关闭及诊断预算耗尽时原结果保持。prepare仅核三份Host程序源码，配置在官方实际读取帧才进入RAM。本轮沿用WebSocket60秒、Gateway120秒、CLI90秒、idle180秒及outer480秒测试预算。独审与唯一actual尚待执行，默认性能、CLI完整退出与模型业务after仍须实际证据。


## RPC trace的非目标帧过滤

V45实际在正常WS导入约61.436秒后再次超过测试握手预算，两项ACK及origin读取均未到达。V46入口为私有 `run_gateway_cli_runtime_v46.py`。工具源码确认，RPC trace对Gateway每个global事件先调用两次帧认证，认证函数在末尾才比较code，之前已拼接Path及读取模块属性。

本片仅在同一RPC trace的原委托后、原认证前，对两个已核proof code先做固定数量比较。非目标帧立即返回原委托结果，目标继续接受原module/file/globals认证、原line trace及handled-error观察。原RPC结果与异常对象、请求参数、response及其余helper保持。等待预算、正常冷导入顺序和Host程序源码保持。

完整七层trace已安装、合成proof激活的局部对照中，24层栈下20000次代表性函数调用，原链245.619毫秒，优化链116.771毫秒，均记录20026个global call。该fixture未prepare、真实Host导入0、模型请求0，数据仅量化这段局部工具开销。86项局部检查包含84项模块回归及2项激活链对照，覆盖原RPC异步成功/失败、原response/exception identity、同code异globals/错module路径拒识别、非目标委托与其余嵌入helper文本保持。

操作者比较本轮实际WS阶段耗时、握手结果、两项ACK，再核首次输入、`/quit`、正常退出和业务after。局部优化对真实导入的改善与历史超时根因仍待actual。origin配置实际读取尚未证明，既有outbound拒绝的真实应用来源仍未归因。


## 失败终态的独立公开小回执

V46实际握手与两项ACK到达，origin配置真实读取352字节并关闭流，随后CLI在控制器期限前持续存在。已保存UI明确包含 `UNKNOWN / BOOT_GIT_REQUEST_REJECTED / TrialRejected` 的大JSON片段，4096字符摘录截断了后续位置。原控制器只逐行解析完整无marker的JSON，因此failureframes为空仍留下收证缺口。现有证据尚未定位这次被拒Git的具体caller及命令。

V47入口为私有 `run_gateway_cli_runtime_v47.py`。本片在原outer异常catch的第一句，使用实际捕获对象发一次 `RR_RUNTIME_FAILURE` 小回执，独立于原32项checkpoint预算，每worker最多尝试一次、总长不超过4096字节。内容只含role/PID、公开异常类型、既有固定拒绝code及最多6个公开源码frame，超长frame排除并保留truncated。自由异常消息、argv、参数及正文继续留在进程内。发送失败只记录公开诊断异常类型，原大报告、原捕获对象及原退出继续执行。

控制器按本轮PID、role和固定event提取该marker。操作者先查看 `worker_failure_checkpoints`，结合已有ACK、输入render、`/quit`、原终态及业务after判断本轮结果。独立marker用于保存真实失败位置，后续Git权限、observer、输入门与等待预算保持。

真实3.14的88项模块检查含本片4项，执行原outer catch AST及原controller提取语句，覆盖原32预算已满仍收证、一次性限制、private error及过长frame裁剪、writer失败后原异常对象与SystemExit2保持，以及大JSON混合PTY下的marker和PID/role绑定。V47真实失败位置与CLI完整输入退出仍待唯一actual。


## Banner本地HEAD的固定环境适配

V47独立失败回执定位到 `banner.format_banner_version_label` 第232行，经 `source_check._git_stdout`、`_git_run` 进入 `source_git_env` 第46行的safe-directory配置探测。必要源码确认banner该行仅查询本地 `rev-parse HEAD`。`source_git_env` 与 `_git_run` 均没有env参数，本片据此采用固定源点的局部环境基底适配。

V48入口为私有 `run_gateway_cli_runtime_v48.py`。原四帧caller、code、globals、路径与行号，以及固定HEAD参数/root共同认证后，临时为原46行提供本测试清环境基底，继续执行官方原去targeting、optional locks与NO_LAZY_FETCH处理。基底getter的捕获、所属线程、替换与finally恢复位于同一RLock。窗口内其他线程及未知caller继续转原getter。

原68行实际run仅接受固定argv、Host程序root、原5秒及完整kwargs，经已审capture执行真实 `/usr/bin/git -C <Host程序根> rev-parse HEAD`，子进程cwd固定本轮BASE。原二进制/仓库/config身份pin、128/4096字节流预算、所属进程组及cleanup保持。公开命令类别为 `banner_head`，原rc/stdout/stderr由CompletedProcess交回原 `_git_stdout` 与banner处理，原值留RAM。未知Git、通用gitconfig及其他环境调用继续走原门。

操作者核 `banner_head` 实际rc/字节数/timeout/cap/cleanup、已有两项ACK，再核首次真实输入render、`/quit`、正常退出及业务after。V48真实程序HEAD、完整CLI退出与jointafter尚待actual；既有outbound应用来源仍未归因，拒绝保持。等待预算、observer、Auth、Native及Host源码保持。

真实3.14的94项模块检查包含本片6项。临时真实Git验证正常HEAD、unborn的rc128/stdout5字节与官方无HEAD fallback、未知caller/错模块拒绝，原NO_LAZY_FETCH映射故障时异常对象与getter恢复，以及活动窗口其他线程转原getter。两个有效banner线程确定性交错后均得到原结果，getter恢复为原件。此前fixture导出旧测试类及unborn字节预期错误的失败记录单独保留，最终原始流与冻结绑定。


## 本测试的显式等待配置

V48实际再次观察到约65.944秒WS冷导入，超过此前本测试60秒握手预算，banner新路径尚未到达。V49入口为私有 `run_gateway_cli_runtime_v49.py`。本轮由root选择将本测试固定loopback连接的公开 `open_timeout` 参数设为120秒，CLI首次ready/退出观察预算设为180秒，outer设为600秒、caller为615秒。Gateway身份ready预算120秒、idle180秒及单次identify整体1秒保持。

本片仅同步这些具名时间参数。官方原connect仍传10秒，固定source/domain/port/path/参数及身份门验证后，由既有测试wrapper提供120秒；其他调用继续走原值。V48固定banner HEAD及环境修复继续携带，原Auth、异常、权限、拒绝、正常输入render和 `/quit` 验证保持。

操作者查看握手 `test_open_timeout_seconds=120`、实际阶段耗时与两项ACK，再核首次render、正常 `/quit` 及CLI/Gateway退出、业务前后联合结果。6项真实3.14定向fixture验证新参数、协议对象身份、原超时cause、未知endpoint/source拒绝、非目标调用10秒保持，以及其余嵌入helper文本保持。已充分的V48局部94项结果作为历史引用，本轮没有重跑整套。

这是当前测试的显式预算配置。官方默认10秒性能与OS强隔离仍未证明，V49实际闭环仍待唯一actual。额度fresh观察ordinaryUsageAllowed=true，primary17%、weekly97%，原观察保存在私有小记录中。

## V50 欢迎界面完整只读 Git 链查验

本轮入口为私有 `run_gateway_cli_runtime_v50.py`。在 V49 基础上一次覆盖正常 banner 的五种固定查询：完整 HEAD、最新本地 tag、origin/main 与 HEAD 的八位短 SHA、相对 origin/main 的 ahead count。每种查询同时绑定原 source/code/globals、父调用与行号、argv、cwd、原3或5秒预算及完整kwargs。继续使用已审清环境、有界capture和所属进程清理，8次命令上限与未知调用拒绝保持，不执行 fetch 或 Git 写操作。

操作者执行已审核入口后，核对 `git_metadata_probe.results` 中五种类别的真实退出码、字节数、timeout/cap与cleanup，再看 describe/session ACK、真实输入渲染、正常 `/quit`、CLI/Gateway退出、完整worker以及业务前后指纹。缺失的本地tag或upstream由官方原函数fallback处理，不能造版本或改返回值。状态与最终实际证据入口见[STATUS](../STATUS.md)。

本轮恢复保存 `V50-RESTORE-LOCAL-TESTS.json` 和原流，8项完整banner fixture与6项原等待配置检查通过；历史充分回归引用原V48证据。临时Git测试覆盖正常五查询、缺tag/upstream、unborn、未知caller/模块、环境异常身份与恢复、非所属线程拒绝及两个合法线程交错恢复。这些局部结果不证明真实输入就绪或模型回答。零模型启动阶段不发送聊天请求；模型体验须在完整输入退出验收后按既有独立预算门推进。
