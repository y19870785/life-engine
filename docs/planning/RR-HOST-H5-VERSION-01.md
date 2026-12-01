# RR-HOST-H5-VERSION-01：单次版本标签观测运行器

当前状态只见[STATUS](../STATUS.md)。依据[H4准入设计](RR-HOST-H4-RUNTIME-DESIGN-01.md)和私有最终设计0fe1c689...。本片授权范围仅本地实现、替身测试、修复和独立复审，真实Host/managed解释器执行未授权，不能用一般“继续”触发执行。

## 固定观测合同

候选仅`/home/hechao/.hermes/tools/python-3.14.7+20260901-linux-x64/bin/python3.14`。重用固定受审H1完整来源的无链接祖先/目录fd帮助器和具名链，从python3开始，最多目录16/候选4/readlink4，链接文本接受4096/16384；目标必须为python3.14 regular、当前大小115747328。只元数据，不重hash或读取终点内容，不把H3历史hash当当前执行内容绑定。

未来一次运行先uid=euid1001/平台能力门，再无链接受限链核查。终点只能只读O_NOFOLLOW打开一次，fstat绑定本次六元identity。不得用重新解析绝对路径的exec冒称绑定；实现须明确采用已打开fd执行（平台不支持就拒绝），或在设计审报告无法兑现而停止，不能静默退回路径执行。不声称历史摘要和本次执行已原子绑定；同uid可改原文件的边界仍未消除。

候选固定argv为T、-I、-S、-B、-c及`import sys; print((tuple(sys.version_info),sys.hexversion,sys.abiflags,sys.implementation.name,sys.implementation.cache_tag))`，只观察版本和ABI标签线索。无Hermes/import业务模块/tools/MCP/网络或模型入口。

未来新隔离目录仅`/tmp/life-engine-rr-h5-version-20261031-v1`，作为HOME和cwd，0700且归uid1001。必须检查/tmp及该名字无链接、不存在才创建，若已存在一律拒绝而不复用/清空。若有必要的子目录则不在本合同，不能自动添加。收尾仅在创建回执及身份仍一致且为空时rmdir本次目录；绝不递归删除、擦除未知文件或默认Home。失败/漂移/不空保留路径并固定失败码，不输出其内容。

环境从空map构造，仅LANG=C、LC_ALL=C、TZ=UTC、HOME=上述新目录；不继承PATH、PYTHON*、LD_*、代理或凭据。父监督器可用系统Python执行固定可信启动小段后fd exec，系统Python启动器不等于managed版本证据。只一个managed进程尝试、不重试；父监督器须以真实方法和mock证明fd传递/新会话、输出有界及收尾语义。

stdout/stderr各最多接受4096字节，观测deadline为启动尝试前起5秒，收尾另有最多1秒等待；不把无法打断的阻塞系统调用宣称绝对wall硬限。管道非阻塞/selector每次read前核剩余，达到上限即保守停止，不额外无界收取。stdin关闭，禁shell；等待、错误、非零exit、超时或输出上限均不能完整成功。清理仅本次新进程组且有启动回执，未能确认收尾则UNKNOWN，不承诺任意子进程逃离会话也被强制隔离。监督进程的退出/管道EOF/收尾必须有界，禁止communicate无界缓存。只解析固定小型版本标签结构，原异常/未预期输出不回显；实际原始流如未来授权执行只保存在Windows私有证据，不保存Host产品数据。

## 证据边界

flags/清环境降低继承风险，不提供OS强隔离；正常loader/stdlib可能读取，不能承诺零文件访问/绝不触及生产数据。没有官方校验参考或操作系统sandbox不是所有版本观测自动新增的绝对前置，但不能以事后输出倒证执行前安全。当前纯本地，绝不为证明功能运行真实目标。

## 实施与验收

新私有2026/10/31/rr-host-h5-version-01下实现，产品187源、旧测试/Schema/拒绝、H0-H4原件及用户脚本保持。先独立范围/设计审核，再实现和实际red/green日志、来源/完整stdin冻结，随后范围+代码独审及必要少量独立mock探针。覆盖固定参数/env/uid能力拒绝、终点名/size/身份/链接漂移零启动、目录已存在/创建失败/身份变动不误删、fd执行不可用fail-closed、启动失败、输出边界/超时/非零exit/EOF等待、进程收尾/文件与目录close失败。每个修改行为有测试，不重复旧产品全量。Mock不证明Linux实际执行，真实CLI/WSL/Host均NOT_EXECUTED。

交付离线试用卡、精确来源hash和argv、实际测试终态、独审及root绑定回执。真实Host范围提案只能是PROPOSED_NOT_GRANTED，不创建Host目录或运行managed/Hermes，不写虚构PASS。版本标签观测将来也不等于扩展ABI兼容、Hermes依赖/隔离、模型请求上限或角色自然度验收；W1/M1和原六门保持。
