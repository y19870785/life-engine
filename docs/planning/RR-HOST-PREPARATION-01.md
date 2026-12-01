# RR-HOST-PREPARATION-01：H0只读解释器库存

日期：2026-10-25。当前状态只见[STATUS](../STATUS.md)。
本片先在本地准备、离线验证及独立审核检查器；实际Host读取须另获下述具名增量授权。
不是Hermes启动、安装、模型调用或六门整体准入许可。

## 依据与范围

原[真实体验合同](RR-HOST-EXPERIENCE-01.md)已获限定授权，但预检仍有六项缺证。
私有`2026/10/23/rr-host-experience-01/PREFLIGHT-REPORT.md`及独审保留原件。
新设计与审核保存在`2026/10/25/rr-host-preparation-design-01`。
旧launcher快照仅指向下面的候选前缀，不证明今天仍存在、依赖齐全或可安全启动。

本地交付在该私有目录内新增标准库检查器及假文件系统/临时数据测试，不改产品源码、Schema、旧测试或Hermes。
原固定包`027219ea...`、唯一目标、三会话/五实际请求及所有拒绝/发送/W1/M1门禁保持；不换包、不恢复自动续跑。

## 待授权的H0实际动作

仅在已运行的Ubuntu中，用既有系统Python隔离模式执行已审只读脚本。
先核发行版运行状态，实际命令显式选择原授权账户`hechao`；未运行即停，不启动发行版。
脚本在参数解析后、文件系统构造前核实际uid/euid均为1001；不符或能力缺失即UNKNOWN、零目标访问。
不调用pwd/getpass/NSS或读取账户数据库来补用户名证明；账户名是授权选择，不能由环境变量冒充身份核验。
系统Python仅为元数据读取工具，不冒充Hermes实际解释器。

拟执行的实际argv为`wsl.exe --list --running --quiet`，确认Ubuntu原已运行后，才使用：

```text
wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -
```

stdin仅传入独审绑定的`h0_inventory.py`原字节，不复制脚本到Host、不启动shell。
`-I`忽略Python环境变量路径并排除当前目录/用户site，`-S`禁用site初始化，`-B`禁用字节码写入；
这不是Hermes实际启动、OS级沙箱或整个OS无副作用的证明。
运行状态检查是调用时快照，不承诺外部操作者并发关闭发行版时的原子无启动保证。
实际执行前须重新核脚本SHA、授权范围和目标；仅保存脱敏JSON，任何异常输出先归类审查，不能自动作为许可继续。

候选程序前缀固定为：

`/home/hechao/.hermes/tools/python-3.14.7+20260901-linux-x64`

- `/`、`/home`、`/home/hechao`、`/home/hechao/.hermes`、`/home/hechao/.hermes/tools`及前缀：仅类型、身份及链接核验，不枚举父目录内容。
- 前缀下`bin/python3`：仅常规文件类型、大小和有界SHA256；链接不跟随，不替换解释器或找其他bin文件。
- 前缀下`lib`、`lib64`→`python3.14`→`site-packages`：仅这些固定候选链；不存在即UNKNOWN，不扩到其他版本、dist-packages、用户site或相邻树。
- `site-packages`非递归枚举，只处理安全ASCII名称的`*.dist-info`目录中的精确`METADATA`常规文件；其他项仅计预算后丢弃名称。
- 禁止读取`direct_url.json`、包代码、entry_points、配置、`.env`、auth、日志、会话、Profile或产品Soul；不执行managed解释器、Hermes、import/bootstrap，不安装依赖、不联网、不建真实目标。

目录/文件通过受支持的Linux目录描述符及no-follow方式打开并核类型/身份，再进行有界读取。
缺少该能力即UNKNOWN，不能用会跟随链接的路径读取替代。假文件系统测试不证明Linux实际能力。
遇祖先/必经目录链接、边界或身份不符即停；候选文件/可选分支链接只报告UNKNOWN且不跟随。
不承诺恶意同权限文件改写下的内容真实性、完整沙箱或永久TOCTOU保护。

## 预算与输出

预算先计数再处理，不能过滤后才计数：

| 对象 | 硬上限/计数规则 |
|---|---|
| 目录核验 | 192次目录打开/核验操作，含祖先、缺失及重复路径；同一操作内部对已持有fd的前后fstat不重复计，独立再次打开/核验仍计数 |
| 枚举项 | 4096项，含被过滤的所有条目；取下一个名字前先核剩余预算，不额外读取第4097项，刚好达上限且无法证明结束时保守UNKNOWN |
| METADATA | 128次候选读取尝试，含缺失/拒绝；单件1MiB，总内容16MiB |
| python3哈希 | 独立64MiB上限，不挤占METADATA预算；超过则UNKNOWN，不无界流读 |

文件大小先从已打开描述符核定，再限量读取并核同一描述符读后身份/大小；变化或短读不算完整。
超预算立即停止并标`INVENTORY_BUDGET_EXCEEDED/UNKNOWN`，不得以部分库存冒充完整。
祖先重核的stat/fstat本身失败也视为身份保护失效，整次停止，不能误归为普通候选文件缺失后继续。
停止时显式关闭枚举迭代器/scandir上下文及已持有描述符，不依赖垃圾回收及时收尾。

输出仅固定候选标识、安全字段、文件类型/大小/摘要、计数及固定reason code。
Name、Version、Requires-Python采用明确受限ASCII语法和长度；未知内容固定`REDACTED`。
Requires-Dist仅输出严格验证的依赖包名；约束、extras、marker、URL/本地路径/直接引用原文均不输出。
不保存METADATA原文，不回显原异常/输入参数；只保存检查器的脱敏JSON及该输出hash。
检查器解析失败须固定JSON、无参数/usage回显，尚未访问文件系统；中断类异常不伪装为成功。

## 本地预先验收

先冻结脚本/验收合同，再离线验证正常静态库存、未知位置、类型/链接拒绝、身份/读取变化、
每类预算（含过滤项和重复尝试）、恶意URL/路径/未知字段脱敏、解析错误零文件访问。
Linux描述符行为未实际执行时明确NOT_EXECUTED；不用Windows替身测试升级Host证据。
独审发现问题先最小修复再复审。产品187源/冻结包保持原hash，无理由不重跑历史全量。

用户可在本地运行随交付提供的离线测试，观察合成秘密哨兵不进入回执、链接不读目标、
超预算不输出完整结论。真实执行前核脚本SHA/实际argv/原范围授权；未获本次H0授权不运行WSL。
具体离线命令见[试用卡](../trials/RR-HOST-H0-OFFLINE.md)。

## 能证明与不能证明

执行完成、静态库存完整性与Host准入分开报告。H0最多给出本次获准范围的静态文件库存。
不能证明实际Python运行版本、可import、ABI/动态库、依赖满足、无恢复启动、数据隔离、
正常凭据可用、工具/MCP关闭、真实API硬上限或模型体验。六门仍须逐项另证，缺证保持HOST_GAP。
如果后续需要新启动方式、复制/修改Host、transport适配、代理端点或换包，另立精确范围；H0不预批。
