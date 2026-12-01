# 当前修改版M1名称清单：单次只读提案

依据[任务](RR-HOST-SOURCE-CATALOG-ADAPTER-01.md)、[设计](RR-HOST-SOURCE-CATALOG-ADAPTER-DESIGN.md)及[本地卡](../trials/RR-HOST-SOURCE-CATALOG-ADAPTER-R3.md)，当前能力见[STATUS](../STATUS.md)。**这是待新增专项批准的提案，尚未获批或执行。** 用户选择保留当前Host修改版仅决定准备方向，旧三声明/CFG等许可均不覆盖本次名称访问、披露或Windows保存，不复用。

## 本次精确范围与风险

一次受限元数据/名字观察：只针对 `/home/hechao/.hermes/hermes-agent`，以冻结M1规则有限递归；不要求用户先知未知目录全集。未来若批准，允许规则覆盖的未知相对名、DIRECTORY/REGULAR类型及regular的stat大小保存到本提案私有证据根。**文件名也可能敏感；ASCII与排除集不是secret检测保证。** 本次不是正文/完整源码快照许可。

固定父链 `/`→`home`→`hechao`→`.hermes`→`hermes-agent` 的nofollow目录stat/open/fstat/身份守卫属本次系统probe；UID预期0/0/1001/1001/1001，Guest有效UID/EUID1001。根内同设备、regular nlink1，拒链接、特殊文件、硬链接/设备/身份变化。父链仅metadata，不读取所属Home配置、profiles、World或会话；根内排除项不stat/进入。Windows仅先取运行发行版metadata（list双流各4096B，确认Ubuntu已运行，不启动新发行版），再经固定Ubuntu/hechao系统 `/usr/bin/python3 -I -S -B -` 运行已审自编probe。正常Python/标准库加载会读系统运行文件，不等于目标正文读取；**目标正文open/read/hash为0**，不导入/执行Host源码。

M1段规则`[A-Za-z0-9_][A-Za-z0-9_.-]*`，原名不strip/NFKC，组件≤64B、相对名≤240B、深度≤16；拒`.`/`..`/分隔歧义、Unicode、不批准类型、重复/casefold碰撞。排除先于included语法/stat：任一组件casefold命中D，或leading-dot，或敏感后缀即不进入/披露；原始单组件结构先拒逃逸。

D固定为`.git,.hg,.svn,.venv,venv,env,node_modules,__pycache__,.pytest_cache,.mypy_cache,.ruff_cache,.tox,.nox,build,dist,.cache,cache,caches,downloads,tmp,temp,logs,sessions,profiles,conversations,checkpoints,artifacts,outputs,data,state,memory,memories,world,soul-store,.ssh,.gnupg,credentials,secrets`；后缀为`.pem,.key,.p12,.pfx,.sqlite,.sqlite3,.db`。`__init__.py`/`_compat.py`可保留，`__pycache__`先排除。规则可能遗漏敏感名字或排除必要资源；两者均不能解释成安全/完整源码证明。

## 读取、计费与保存上限

| 边界 | 固定上限 |
| --- | --- |
| 逻辑清单 | 目录初开/枚举≤1024（含项目根），entries≤4096（含排除/未知/目录），next≤5120（含EOF），rows≤2048，名称buffer≤1MiB。 |
| 文件size metadata | 单regular stat size≤8MiB、size总和≤128MiB，全部只是metadata，**没有对应内容读取**。 |
| Python目标OS API | stat+fstat≤200000，open+scandir构造≤65536、scandir≤1024、next≤5120，含固定4额外祖先与所有guard/失败路径；达到即停，不保证能跑满所有逻辑cap。 |
| 资源 | managed FD/iterator预算单位≤32，每iterator预留2；非精确dup数或全进程硬峰值证明。资源未知/关闭失败拒绝成功，每取得的受管资源唯一close且续清其余。 |
| 输出 | 新wrapper ASCII JSON+单LF严格<1MiB（包络≤663552B）；摘要<16384B。target stdout cap1048576/stderr4096；严验前不落名称，畸形/不完整片段只保固定码/有界计量，不保存原文/可猜摘要。 |
| 时间 | Guest目标30秒、收尾观察2秒；list12+2，target45+2，13秒为设计启动余量非保证；两阶段名义61秒。最外层总检查点75秒含本地前核/启动/收证余量，预留2秒Transport收尾，观察时长取剩余budget−2，非旧45秒总wrapper。 |

操作先预占，不重试/退款；deadline/类型/祖先或文件身份/预算/iterator构造不确定/close/编码/传输/stderr/帧退出不符均停止，不扩大规则/预算、换目录或补探针。阻塞syscall/持久化不承诺绝对wall；超时UNKNOWN，外层结束不证明Guest已终止或Host已清理。

Windows新证据根固定 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-adapter-01`，未来只新建ACTUAL/RUN-001、内外单次标记和受控证据，不覆盖原件。有效帧只含规则允许的path/kind/size、固定计量/原因/资源标志及不完整性；保存已审probe源码、许可/摘要/时间/退出/清单和摘要。最外层stdout/stderr各≤4096B，仅内层固定summary；目标正文、生产凭据/配置、profiles/World/角色内容、网络下载/安装/模型/发送均不在范围。

结果至多SOURCE_SUBSET、来源INCOMPLETE、build NOT_PROVEN；旧内核SYNTHETIC_PROTOCOL_ONLY标签保留，新wrapper只是未独审的adapter返回数据层，真实来源须本次原流+PREEXEC/单次链独审另证。不得据清单断言commit/完整source snapshot/body、ABI、闭包、可安装、隔离或体验。

## 已审工具与未来一次绑定顺序

| 固定输入 | SHA256 |
| --- | --- |
| Guest | ed4ed79b4ee8408977ab08c29b18aa94d776fbfe2eb60e4ed22ab7943e5ad0bd |
| receiver | 67bcf3cbbfd4166a4c84c56a57ece72a0bcf3a6b33e9ea5cea7fe620a9621fc7 |
| invoker | 5da790e2e461d6d7f98238f55d42587034ca58533bd8e0506dbead70e0fef9ea |
| B Store R3代码CHECK | fccb53aa5d78b72eaad89e5d9e5940fd231a529bdaca01a89eac326f4c565799 |
| root R3代码复核 | ef5f6d40b32c82d483e5ad54e35e904576066c9f1fc229fe626f4a1c1050a0f3 |
| 内层默认禁用模板 | 5048e25848d3705025120b7d5310e7e819064fdf111de921396b5388384bd9e4 |
| 最外层默认禁用模板 | 286adf8c760512249d0b84f2127e2e1be841f77f42f0bbad05c4af4b99b69ee6 |

模板名分别为私有ROOT-CATALOG-ACTUAL-TEMPLATE.py和ROOT-CATALOG-RUN-ONCE-TEMPLATE.py，许可bytes/hash、outer目标脚本/PREEXEC/permit hash全None，默认在任何读AUTH/claim/launch前拒绝。当前不生成AUTH8/permit9、不调用模板。

未来顺序：①本提案与模板静态独审；②用户明确批准本次规则覆盖的未知名称/metadata披露及Windows保存；③root产生新scope许可并只填内层两数据字段，形成ROOT-CATALOG-RUN-AUTHORIZED.py；④B PREEXEC绑定该实际内层脚本、已冻outer模板/允许数据字段、工具/任务/许可，含authorization_id/task_sha256/decision/blockers/bindings；⑤PREEXEC回执落盘后，按其SHA/实际内层SHA/permitSHA三个数据字段派生最外层，root另核最终outer SHA。**PREEXEC不要求包含嵌入自身SHA的最终outer SHA，避免循环。** 新ID固定RR-HOST-SOURCE-CATALOG-ADAPTER-01。

外层在有效PREEXEC后先原子新建ROOT-CATALOG-ACTUAL-INVOKER作为单次claim，之后任何来源核对/读取AUTH/内部运行失败都消费；内层继续在读AUTH、建ACTUAL或任何WSL前早claim。旧标记/输出已存在即停，不删除或自动再试。只有全链实际证据独审后由root更新STATUS；本提案不表示批准或执行。B唯一测试目录、027219条件权限、39de另批及W1/M1/Schema8/REAL_SEND门不变。
