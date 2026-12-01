# STATE-SELECT唯一状态对象的具名单次只读提案

当前进度见[STATUS](../STATUS.md)，固定设计见[任务书](RR-HOST-STATE-SELECT-01.md)，用途见[环境准入合同](RR-HOST-ADMISSION-02.md)。本提案待工具、来源和默认禁用模板全部冻结并完成独审后提交批准。

## 观察对象与决策

固定项目根为 `/home/hechao/.hermes/hermes-agent`，固定观察Home为 `/home/hechao/.hermes`，唯一状态文件为 `/home/hechao/.hermes/installs/a02e489949921247/facts.json`。本次评估所属安装记录能否提供依赖generation候选。未来隔离体验Home沿原合同，其环境解析须有各自证据。

先核项目根5目录，再核状态文件祖先6目录，目录初次打开尝试合计最多11，regular文件尝试最多1。固定身份复核成功路径最多72次stat、96次fstat，lstat为0，打开与关闭各最多12次、文件read最多1次。固定对象均逐组件nofollow，探针UID/EUID1001。facts元数据与选择字段在完整读取、身份复核和全部关闭成功后发布。失败帧可保存固定诊断、计数、资源关闭标记和可选的初次已核项目快照。该项目快照仅说明初次观察。

## 读取与输出权限

此次请求该facts文件最多32768字节的完整有界内存读取权限。请求和返回字节分别计量，均以32768为上限。内存缓冲用于摘要与严格UTF8-sig JSON解析，任意层重复键和非有限数均拒绝。

保存的机器帧仅含固定元数据、摘要，以及packages、venv的类型和environment存在性、类型及符合策略的路径值。文件其余键值及完整JSON保存范围为零。路径UTF8最多1024字节，要求固定generations绝对前缀和安全词法形式。发现值只登记为candidate_verified=false的候选。

缺失状态文件、无提交值、坏结构与候选存在分别输出固定分类。身份、权限、关闭、编码、路径或输出预算异常使用固定reason。ASCII单行JSON加LF严格小于16384字节，stderr只允许固定诊断。原始流保存于本机私有证据目录，内容按上述字段白名单限制。

## 探针与单次生命周期

仅原已运行Ubuntu/hechao，先固定wsl running-list，再单次系统Python `/usr/bin/python3 -I -S -B -` 运行冻结读取探针。list双流各4096，目标stdout16384、stderr4096，各12秒观测加2秒收尾。同步调用和Host清理保留既有观测边界。

私有收证根固定 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-state-select-01`，ID为RR-HOST-STATE-SELECT-01。批准后新AUTH8与permit9绑定精确root、id、nonce、argv和来源摘要，模板只填写两项许可常量，另经独立PREEXEC。持久调用标记先于AUTH读取、ACTUAL创建和传输，失败消费本次许可。

模型、Hermes及发送请求预算均为0。候选路径的实际身份、ABI和依赖留待后续有范围的观察。原体验合同授权及前置门继续适用，此次增量权限仅覆盖上列状态对象和探针。

## 冻结绑定

本地实现、修复回归和代码复审已完成。模板两项许可常量默认None，以下摘要固定待批准范围。

- Guest SHA256为 `47940378158ad3095ba7828fcd06a557aa51d9072182c3002c6d4bcb4470553f`。
- receiver SHA256为 `c8c36425c4cc6dcd28401cab9c1cb435464df21da8095efa111d8298953df6a1`。
- invoker SHA256为 `4db4f3f4d2aa94392b8306de231f1086abbfff85001c9834d203912d8efb0640`。
- task SHA256为 `921948fad629fcc24f276ea66fc5e226e269095cb16cc95d1b37ff98fffb2094`。
- 代码复审 SHA256为 `5c6d6462e01c87d28482630060805aec4f0581a38eb176fd6b0f9c73331766d2`。
- 默认禁用模板 SHA256为 `8ff56beb3f081e5e6720fa1f6ffb55626ba937687b6502e2f19f4ca48231d879`。
