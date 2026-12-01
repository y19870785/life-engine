# RR-HOST-H11-PM-REVIEW-01

依据[H10实际停止证据](../trials/RR-HOST-H10-ACTUAL.md)与[交付规划](ROLEPLAY-RECALL-DELIVERY-PLAN-2026-11-04.md)，当前进度见[STATUS](../STATUS.md)。本片先完成本地审阅工具与具名提案；真实执行另待该提案的明确批准。

## 决策与对象

H10已观察PM摘要变化且未导出片段。需要审阅新程序，才能判断原固定行窗与环境选择规则是否仍适用。唯一程序对象是 `/home/hechao/.hermes/hermes-agent/pm/environments.py`，观察锚点为 `40b5fb014b07ad7c7187352bacb9b79581da4c1304d2e86768eb5dfd95a2ea2b`，观察size27819。匹配只表示可供审阅，`baseline_accepted=false`，不能替换旧ac5a基线或证明实际依赖。

逐组件nofollow，固定UID/EUID1001，仅该路径6个祖先目录及1个regular文件尝试。单文件与总请求/返回各32768字节上限，操作前计费；按快照size读取，身份前后、两类字节计量与全部关闭通过后才允许输出。任何摘要变化、类型/链接/身份/关闭失败均停止，片段为空，不沿引用继续访问。

## 输出与传输

从同次已hash缓冲导出完整程序的逐行脱敏文本，严格UTF8；允许TAB/LF，单行源最多2048字节，最多1024行，源行与脱敏行补LF后各不超过32768字节。复用既有关键词整行脱敏规则，覆盖有限，包含注释与docstring。不编译、不import、不执行Host程序文本。材料只作为UNTRUSTED_PROGRAM_SOURCE保存。

ASCII单行JSON加LF严格小于524288字节；任何超限返回固定UNKNOWN空片段。设计必须计算逐行元数据、转义和固定帧开销的最坏上限，并测试实际帧上限与拒绝路径。

仅原已运行Ubuntu/hechao：先固定wsl running-list，后单次系统Python `/usr/bin/python3 -I -S -B -` 运行冻结读取探针。list双流各4096，目标stdout524288/stderr4096，各12秒观测加2秒收尾，保留Windows同步调用与Host清理证据边界。不得执行Hermes、launcher、新解释器或模型。

## 本地实现与审核

私有根固定 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h11-pm-review-01`，authorization_id为RR-HOST-H11-PM-REVIEW-01。先设计审，再复用H9/H10已审基础的最小扩展，生成独立Guest/receiver/invoker；不改旧原件。新schema为H11_PM_REVIEW_V1，默认许可为None。

覆盖真实SourceFS与OS替身耦合、摘要变化早停、精确字节/行/帧边界、全部关闭后同buffer提取、异常空输出，以及调用标记早于AUTH/ACTUAL/传输、重复调用和旧许可拒绝。只本地fake/mock测试，不重旧产品全量。

代码独审、原始测试流/终态及来源manifest完整后，再冻结具名提案和默认禁用模板。批准后新AUTH8/permit9、nonce与root/id/argv/source绑定另经PREEXEC，单次失败消费，禁止复用H10许可。没有批准不创建live授权或触发WSL。

## 交付与边界

交付工具、必要测试、独审、试用卡和可核验提案。真实执行若另获批准，其证据和静态规则审阅另行收口；若窗口或内容不足以决定，记UNKNOWN并收敛剩余环境选项，不反复扩大读取。产品187源、用户脚本、旧基线/许可、Schema和W1/M1门禁保持，REAL_SEND=NO，模型请求0。本片不提交、push、安装或部署。
