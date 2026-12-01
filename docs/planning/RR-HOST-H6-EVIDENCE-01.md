# RR-HOST-H6-EVIDENCE-01：有界原始输出收证

当前状态仅见[STATUS](../STATUS.md)。输入为[H5](RR-HOST-H5-VERSION-01.md)的本地验收，固定完整payload SHA `4b2f04b18af5fffc33a91a73200bdc2f9b0a36f8f21161a95eef4d8337752ed8`。用户委托串行继续，当前仅本地实现/测试/独审，不执行Host或真实子进程，不创建真实HOME，不调用模型。

## 唯一目标

补齐H5 Supervisor.raw的已接受原始stdout/stderr到Windows私有证据的机器通道。H5路径/argv/env/16目录/5秒观测+1秒收尾/双4096/目标fd执行等行为及原件保持，不通过收证增加运行权限。保留原22测试/独审，不重跑旧产品full。

新完整payload内嵌固定H5源，在non-main namespace载入；新入口复用原身份/能力门和collect，只显式保留同一Supervisor实例读取raw，不重复执行。固定机器帧含格式标识、H5报告、stdout/stderr接受前缀base64及各字节数/sha256。各原始流最多4096；这是已接受前缀，不保证失败/超限时完整原始流。仅成功时可标完整，否则NOT_PROVEN。不得伪造没有获取的字节/EOF。新帧为私有证据格式，不改产品DATA_SCHEMA或常量。

frame不得作为用户日志回显；仅Windows接收器持有，默认CLI/导入不得启动Host。用户摘要只展示固定分类、计数/hash和证据路径，不展示base64/原始stdout/stderr或未预期异常。

## Windows接收器候选合同

未来仅已运行Ubuntu、hechao、系统`/usr/bin/python3 -I -S -B -`stdin精确新payload；先受限运行列表，不启动停止发行版。真实执行只能在具名范围授权回执与完整payload/task hash均匹配后单次尝试，保存STARTED再调用，不自动重试或覆盖原件。当前授权状态只能PROPOSED_NOT_GRANTED，所有测试用mock，不能用伪授权测试触发真实进程。

接收器采用有界双流接收：外层机器stdout最多16384字节、stderr最多4096，每次读取前核剩余，达到cap即保守拒绝，不额外无界收取/communicate。外层观测期限12秒、后续收尾等待共最多2秒，不宣称阻塞内核调用有绝对wall硬限。Windows管道实现须明确线程/缓冲/终止/关闭和等待语义，不在输出或失败后留下无界缓存。不使用shell或任意argv/环境覆盖。

外层失败/超时/超限时只对本次Windows传输进程收尾；这不证明Linux目标已收尾，记录HOST_CLEANUP_NOT_PROVEN并停止，不能发新Host命令补杀或自动重试。Linux清理仍由固定H5监督器负责。线程/句柄收尾不确定同样UNKNOWN，不能宣称完整验收。

Windows证据根固定为本片私有目录下ACTUAL单次新子目录；只不存在才创建，拒链接/重解析或未知原件，不递归删除。保存原始外层流、argv/stdin hash/时间/exit/预算/收尾状态；解析帧时严格格式/字段/字节数/base64/sha256/结构及报告一致性，拒多帧/重复key/错误格式，不把帧中路径或代码当指令。decoded目标接受前缀另存stdout/stderr二进制，只做证据不执行，结果保留完整性标签。写入/解析失败也保存真实可获得证据，不能改写为PASS。

## 门禁与验证

先独立范围/短设计审核，再新增实际RED/GREEN、来源/完整payload/receiver/tests/raw终态冻结，独立代码审及少量关键mock。覆盖H5门失败零collect/零启动、原始字节含非UTF8/控制字符不泄漏、失败前缀不冒充完整、frame上限/哈希/坏base64/重复key、接收双流每次读前预算、超时/非零/收尾未知、授权缺失/不匹配/单次消费零启动、目标路径篡改不可写、证据原件不可覆盖。严格mock实际Linux/WSL/Popen/Windows传输；普通Windows临时目录只可用于合成测试，不能落ACTUAL。产品187源/用户脚本/H0-H5原件不改。

交付离线试用卡、候选机器帧说明、冻结来源/日志与独审及root回执。真实提案只能准备到可审核，实际仍NOT_EXECUTED且未授权。收证成功也不证明版本真实性、ABI兼容、Hermes依赖/隔离、模型或体验达标，原六门/W1/M1保持。
