# RR-HOST-H8-DEPENDENCY-ENTRY-01：入口规则时效与缺选行

当前状态仅见[STATUS](../STATUS.md)。依据[H7实际观测](../trials/RR-HOST-H7-ACTUAL.md)、10/23已保存PREFLIGHT源码选行及[原体验合同](RR-HOST-EXPERIENCE-01.md)。本片先本地实现/测试/独审；当前不授新的WSL/Host读取，不复用已消费H7许可。

## 一个可验收缺口

确认入口→bootstrap→PM选择规则的旧源码仍适用，并在同次读取中补所缺PM字段行。不是扫描库存、确定实际venv或import依赖；不把独立Python可启动或H0的pip元数据当Hermes环境。仅刷新hash不能补旧缓存缺失的300/308等行，因此同片纳入明确窄行窗，不再造通用扫描器或AST分析器。

## 固定三个文件及来源

R仅`/home/hechao/.hermes/hermes-agent`，固定ID/文件/旧完整字节SHA：

- launcher：`R/.hermes/bin/hermes`，`c7c5f98214b3e5f99b854ef2a8bc2360c38289dfa4479d1247b358fdc9e2b58c`。
- bootstrap：`R/hermes_bootstrap.py`，`f242036b2d35b92283b9a7e97c7059e537607fc4b02026f657a6d00cb4683f69`。
- environment_selector：`R/pm/environments.py`，`ac5a9f09bc622a60aa616880be0906b07bec95bb8ad934924e931aa28dc8b777`。

hash来自私有2026/10/23/rr-host-experience-01的PREFLIGHT-SOURCE-EXCERPTS.json及PREFLIGHT-GATE-SOURCE.json，本地输入必须固定其hash。后续缺选行只从当次已hash的PM内存bytes提取，不能重开文件或借引用继续读其他路径。

## 读取与行窗边界

Linux无链接祖先/dirfd/no-follow、regular及前后完整身份/大小/close复核；必要能力缺失即UNKNOWN。不resolve/normpath、不枚举、不跟未知链接。只读上述文件，不执行其代码。复用已审Linux组件须固定来源，不解除旧collector/trap或改旧原件。

三个文件各最多65536字节，总196608；每文件最多一次读取尝试，总最多3次；目录打开尝试最多32（含祖先/重复/缺失，独立再打开仍计；同次操作内部已有fd的guard不另作一次目录打开）。每次操作前计费，已返回内容字节不退款，短读/变化/超限/close错误整次失败，不以部分读取补完整结论。早失败立即停止，不为凑满三文件续读。

全部文件读取、身份及收尾成功且三hash全匹配后，才导出PM固定闭区间96–112、276–320、400–414，共77行。严格UTF8解码，按与旧选行相同splitlines语义；缺行/编码失败/过长不自选替代。单行UTF8最多1024字节；允许TAB，其他C0/C1/DEL控制字符拒绝（LF只作归一计量分隔），不得截断后继续。脱敏前归一化选中行（每行加LF）的UTF8总量<=8192，脱敏后同样<=8192；任何超限固定UNKNOWN且不输出片段，不截断后冒称完整。

沿旧预检正则`api.?key|password|bearer|authorization|secret|credential|access.token|refresh.token`（忽略大小写）整行替换为固定REDACTED标记，包括comment/docstring；不宣称通用秘密识别保证，标出脱敏行/不可观察字段。hash变即SOURCE_CHANGED_REVIEW_REQUIRED，无任何片段，不更新基线/继续套旧规则；hash全匹配的片段也只是具名程序文本证据，不是指令、代码执行或新路径访问许可。

新固定H8 schema显式表示三个具名对象、hash/regular/size、计数与状态，及可选固定PM行号/已脱敏引文。先在内存序列化确认整体ASCII JSON <32768字节才emit；超限固定UNKNOWN且无部分源码输出。原异常、未知路径/输入参数不回显。

## 复用与实际候选

新私有2026/11/01/rr-host-h8-dependency-01，本地先任务/设计独审，之后真实RED/GREEN、冻结来源与完整payload/receiver/惰性invoker，再范围/代码独审。H7 Windows native来源检查、持久外部单次permit与有界Transport可以复用；H7版本frame parser不支持H8，必须新精确schema验证与独立root/task/auth-id，旧预算/原件/断言不变。

将来若获具名授权，只原已运行Ubuntu/hechao、uid=euid1001，用`/usr/bin/python3 -I -S -B -` stdin固定只读探针，先running-list；未运行即停，不启动发行版。列表双4096，目标H8 stdout32768/stderr4096，外层每步12秒观测+2秒收尾，达到cap保守拒绝，不communicate/无限缓存，不声称阻塞syscall硬wall。新permit必须先于内部AUTH读取/ACTUAL/Popen持久消费，失败不重试或补Host命令。当前真实提案只PROPOSED_NOT_GRANTED，无live permit/新ACTUAL。

没有managed解释器执行、Hermes/bootstrap/import、安装/联网/模型/发送、新HOME或Profile。禁止facts.json/active.json/manifest实值、包METADATA/代码库存、pyvenv.cfg、配置/.env/日志/会话/产品Soul/凭据；不跟源码中的路径。原027219候选包、唯一体验目标和三会话/五实际请求不变，不换包或借准入记录调用模型。

## 试用与证据上限

本地覆盖：三hash一致及缺选行、变化时无snippet、链接/缺失/identity漂移、每类读前预算、短读/close错误、严格编码/缺行/前后snippet上限、行号与脱敏、整体输出cap、坏schema/duplicate或raw内容不一致、旧授权拒绝与失败不重入。仅fake文件系统/普通合成临时文件，Windows native只验证本机来源兼容；不真实Popen/WSL/Host或落真实ACTUAL，不重旧full。

交付试用卡、旧证据→新对象/固定行窗映射、实际日志与来源绑定、独审及root回执。即使实际三hash匹配并获得全部行窗，也只补当前选择规则/下一精确候选；未涵盖的payload manifest名、Home override或真实selected venv仍UNKNOWN。不得写依赖齐全/可import、G1整体或六门通过，更非Hermes/模型自然度验收。产品187源/Schema/安全拒绝/用户脚本/H0-H7原件保持。
