# 新单次M1清单与负面诊断收证提案

本提案申请一次新的受限metadata访问、规则覆盖的未知名称披露及Windows保存授权，执行等待新增范围批准和PREEXEC。当前能力由STATUS维护。 [任务书](RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME-01.md)、[M1适配设计](RR-HOST-SOURCE-CATALOG-ADAPTER-DESIGN.md)、[负帧本地卡](../trials/RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME.md)、[STATUS](../STATUS.md)。

## 本次精确范围与风险

本次拟进行一次受限元数据和名字观察，只针对 `/home/hechao/.hermes/hermes-agent`，以冻结M1规则有限递归，不要求用户先知未知目录全集。未来若批准，允许规则覆盖的未知相对名、DIRECTORY/REGULAR类型及regular的stat大小保存到本提案私有证据根。**文件名可能含敏感信息，规则分类仍可能披露这些名称。**

固定父链 `/`→`home`→`hechao`→`.hermes`→`hermes-agent` 的nofollow目录stat/open/fstat/身份守卫属本次系统probe，UID预期0/0/1001/1001/1001，Guest有效UID/EUID1001。根内同设备、regular nlink1，拒链接、特殊文件、硬链接/设备/身份变化。父链仅metadata，不读取所属Home配置、profiles、World或会话，根内排除项不stat/进入。Windows仅先取运行发行版metadata（list双流各4096B，确认Ubuntu已运行，不启动新发行版），再经固定Ubuntu/hechao系统 `/usr/bin/python3 -I -S -B -` 运行已审自编probe。正常Python/标准库加载会读系统运行文件，不等于目标正文读取，**目标正文open/read/hash为0**，不导入/执行Host源码。

M1段规则`[A-Za-z0-9_][A-Za-z0-9_.-]*`，原名不strip/NFKC，组件≤64B、相对名≤240B、深度≤16，拒`.`/`..`/分隔歧义、Unicode、不批准类型、重复/casefold碰撞。排除在included语法和stat之前执行，任一组件casefold命中D，或leading-dot，或敏感后缀即不进入/披露，原始单组件结构先拒逃逸。

D固定为`.git,.hg,.svn,.venv,venv,env,node_modules,__pycache__,.pytest_cache,.mypy_cache,.ruff_cache,.tox,.nox,build,dist,.cache,cache,caches,downloads,tmp,temp,logs,sessions,profiles,conversations,checkpoints,artifacts,outputs,data,state,memory,memories,world,soul-store,.ssh,.gnupg,credentials,secrets`，后缀为`.pem,.key,.p12,.pfx,.sqlite,.sqlite3,.db`。`__init__.py`/`_compat.py`可保留，`__pycache__`先排除。规则可能遗漏敏感名字或排除必要资源，两者均不能解释成安全/完整源码证明。

## 读取、计费与保存上限

| 边界 | 固定上限 |
| --- | --- |
| 逻辑清单 | 目录初开/枚举≤1024（含项目根），entries≤4096（含排除/未知/目录），next≤5120（含EOF），rows≤2048，名称buffer≤1MiB。 |
| 文件size metadata | 单regular stat size≤8MiB、size总和≤128MiB，全部只是metadata，**没有对应内容读取**。 |
| Python目标OS API | stat+fstat≤200000，open+scandir构造≤65536、scandir≤1024、next≤5120，含固定4额外祖先与所有guard/失败路径，达到即停，不保证能跑满所有逻辑cap。 |
| 资源 | managed FD/iterator预算单位≤32，每iterator预留2，非精确dup数或全进程硬峰值证明。资源未知/关闭失败拒绝成功，每取得的受管资源唯一close且续清其余。 |
| 输出 | 新wrapper ASCII JSON+单LF严格<1MiB（包络≤663552B），摘要<16384B。target stdout cap1048576/stderr4096，严验前不落名称，畸形/不完整片段只保固定码/有界计量，不保存原文/可猜摘要。 |
| 时间 | Guest目标30秒、收尾观察2秒，list12+2，target45+2，13秒为设计启动余量非保证，两阶段名义61秒。最外层总检查点75秒含本地前核/启动/收证余量，预留2秒Transport收尾，观察时长取剩余budget−2，非旧45秒总wrapper。 |

操作先预占，不重试/退款，deadline/类型/祖先或文件身份/预算/iterator构造不确定/close/编码/传输/stderr/帧退出不符均停止，不扩大规则/预算、换目录或补探针。阻塞syscall/持久化不承诺绝对wall，超时UNKNOWN，外层结束不证明Guest已终止或Host已清理。

Windows新证据根固定 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-negative-frame-01`，未来只新建ACTUAL/RUN-001、内外单次标记和受控证据，不覆盖原件。有效帧只含规则允许的path/kind/size、固定计量/原因/资源标志及不完整性，保存已审probe源码、许可/摘要/时间/退出/清单和摘要。最外层stdout/stderr各≤4096B，仅内层固定summary，目标正文、生产凭据/配置、profiles/World/角色内容、网络下载/安装/模型/发送均不在范围。

结果至多SOURCE_SUBSET、来源INCOMPLETE、build NOT_PROVEN，旧内核SYNTHETIC_PROTOCOL_ONLY标签保留，新wrapper只是未独审的adapter返回数据层，真实来源须本次原流+PREEXEC/单次链独审另证。不得据清单断言commit/完整source snapshot/body、ABI、闭包、可安装、隔离或体验。

## 有效负面帧与结果解释

成功清单继续要求exit0和完整传输、空stderr及严格成功帧。负面诊断候选要求exact exit2、complete=false且reason=TRANSPORT_NONZERO，联合冻结Transport的双流终止控制流、cleanup双确认、无kill、wait、两流/进程句柄关闭、固定argv/stdin/caps/45+2完整回执及monotonic期限，字段缺失或矛盾即拒绝。stdout_bytes须匹配原流，stdout_reads至少ceil(N/1024)且至多N+1，stderr0对应reads0或1。UTC记录保留ISO格式和UTC时区，期限与排序由monotonic控制。

候选通过后还须严格ASCII单帧/字段白名单，且status为UNKNOWN、kernel_report为空。只保存该固定原因、受限计量/资源状态及诊断回执，最终结果仍UNKNOWN，可另标diagnostic_frame_saved=true。合法诊断保存不构成清单取得或成功Host验收。畸形/尾随/重复键/非ASCII、stderr、超限、读错误、timeout、cleanup失败或status-exit不符均保留拒绝。

外层Transport的complete包含exit0，因此合法诊断经内层返回exit2时，外层仍可记录UNKNOWN/OUTER_CAPTURE_INCOMPLETE。root需依据新ACTUAL中的严格有效诊断原件独审其取得事实。此次观察只产生新证据，前次398B的内容仍无法确认，也不通过新工具恢复或重放旧尝试。

## 已审工具与未来一次绑定顺序

| 固定输入 | SHA256 |
| --- | --- |
| Guest | ed4ed79b4ee8408977ab08c29b18aa94d776fbfe2eb60e4ed22ab7943e5ad0bd |
| receiver | b88f5a411320fa3dd269828a73e843813f896f96248fb903b79ff1542ee36849 |
| invoker | a161a77bc22b95c485a1284f6fb01f6426398e9c277ad00b32f8080540fcbc31 |
| core | 30df15ebe02953ec62b39c6b444b6bce41a32af93cee1fc6fedd7ba9b9189081 |
| base | 44de30908f8407146ff7a0da2411717e4fbe9e6d2447e8d5464b244fb7d72f76 |
| B负帧R2代码CHECK | 1ce7f2b06feb724fb0e110b61cf3929a348a4478aa8f0f657f19ee4580fb9f85 |
| root负帧本地复核 | 875539de9dcfbdd1d93551ca21849711a6ffcb289dfd31ec5a4f3baa135fd0f4 |
| 内层默认禁用模板 | b22bea604dd8bc0a1afbbe9ec29a1b0f74d5213f01c52a496204f6520aa4f3c9 |
| 最外层默认禁用模板 | 9d19397266d0948b733607d4b5a612a30621e0175bfe92510fe1d4fc55791120 |

模板名分别为私有ROOT-NEGATIVE-ACTUAL-TEMPLATE.py和ROOT-NEGATIVE-RUN-ONCE-TEMPLATE.py，许可bytes/hash、outer目标脚本/PREEXEC/permit hash全None，默认在任何读AUTH/claim/launch前拒绝。当前不生成AUTH8/permit9、不调用模板。

1. 同B静态审核本提案与默认模板。
2. 用户明确批准本次规则覆盖的未知名称、metadata披露及Windows保存。
3. root生成新scope许可，只填内层两个数据字段，派生ROOT-NEGATIVE-RUN-AUTHORIZED.py。
4. B PREEXEC绑定实际内层脚本、已冻outer模板及允许数据字段、工具、任务和许可，记录authorization_id/task_sha256/decision/blockers/bindings。
5. PREEXEC回执落盘后，按该SHA、实际内层SHA与permitSHA派生最外层，root另核最终outer SHA。绑定链由此按序闭合。

新ID固定RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME-01。

外层在有效PREEXEC后先原子新建ROOT-NEGATIVE-ACTUAL-INVOKER作为单次claim，之后任何来源核对/读取AUTH/内部运行失败都消费，内层继续在读AUTH、建ACTUAL或任何WSL前早claim。旧标记/输出已存在即停，不删除或自动再试。只有全链实际证据独审后由root更新STATUS，本提案不表示批准或执行。B唯一测试目录、027219条件权限、39de另批及W1/M1/Schema8/REAL_SEND门不变。
