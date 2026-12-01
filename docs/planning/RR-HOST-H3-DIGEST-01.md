# RR-HOST-H3-DIGEST-01：固定终点受限摘要

日期：2026-10-31。当前状态仅见[STATUS](../STATUS.md)。上一片输入见[H2任务书](RR-HOST-H2-METADATA-01.md)。

## 目标与授权边界

用户在H2实际观察总结及下一步受限摘要核验之后明确“继续吧，完成之前不用再让我审核”。本片据此由root承担技术审核，复用独立代理完成设计、代码及实际证据复审，不再要求用户审核常规产物。只推进已讨论的同一解释器终点摘要，不把续跑解释为允许执行managed Python/Hermes、安装、扫描新依赖树、模型、发送、调度或改产品真源。

H2实测终点为python3.14、regular、115747328字节。这是历史快照，不是当前身份保证。H3当前必须重新观察相同受限链，终点名称严格为python3.14、当前regular大小严格等于115747328，否则内容读取0字节拒绝；不自动适配新大小或新终点。

## 固定范围

前缀仅`/home/hechao/.hermes/tools/python-3.14.7+20260901-linux-x64`，同bin具名集合python3/python3.14/python3.14.7，从python3开始。保持无链接祖先/目录fd及uid/euid1001，basename或精确同bin绝对目标语法；拒外部、未知、环路、父路径及控制字符。无目录枚举/新树/配置/凭据/产品数据访问。

新H3独立内容预算精确为115747328字节，不设256MiB或可调额度。H1的64MiB、H2的0字节及其源码/授权/实际失败原件保持不变。最多一个常规文件打开一次并计算SHA256，分块每次最多65536字节，每次读前核剩余预算；不得额外读取EOF探针。已返回内容字节即计费，后续失败仍保留计数、不重读、不自动重试；不保存/输出文件内容。

目录16、初次候选4、readlink4；链接文本接受单件4096、总16384，仍只是接受门，不冒称readlink syscall硬cap。读前stat、O_NOFOLLOW/O_CLOEXEC/O_NONBLOCK只读open、fstat均须绑定首次regular六元identity及固定大小；末次fstat/路径stat及祖先与整链末尾复核必须一致。文件收尾一次，错误不能被目录close吞掉；失败仍收尾其余fd，禁止重试可能已关闭的fd。任何失败/变化/短读/关闭错误均UNKNOWN且terminal=None、无摘要发布。

## 来源与验证

私有目录2026/10/31/rr-host-h3-digest-01实现新工具、测试、builder和完整stdin payload；产品187份源/旧测试/用户脚本不改，不提交产品代码，不重跑旧全量。固定H1完整payload48d5294715d2caf3e70acfc8d8f5cb587054444c0ec3bad6b15b05e53c393c4f只作为non-main帮助器。旧库存/main/内容/枚举入口在实际namespace阻断，仅新H3受限摘要路径可用；Host数据不得compile/exec。完整payload、base、扩展、builder、测试分别冻结。

实现前独立设计及范围审查；实现后实际red/green、冻结，再独立范围/代码审核及最小边界探针。测试至少覆盖精确大小边界与不等大小零读、异常类型/bool、目标改变、链接/祖先/文件身份漂移、短读/异常/close错误、每块读前预算、失败计数、无EOF额外读、秘密不回显、CLI覆盖拒绝、旧入口trap、完整payload重构绑定。合成大size不分配整文件，mock不等于Linux实际证据。

本地全部通过后root复核冻结来源和原已运行Ubuntu，仅一次执行`wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`，stdin精确受审完整payload；先运行列表，不启动停止的发行版。任何失败不扩预算/重试。原始argv/stdin hash/stdout/stderr/exit与授权记录保存在Windows私有目录；再独立审核实际证据。没有真实执行就写NOT_EXECUTED。

## 交付与证据上限

交付任务书、离线及实际回执试用卡、来源清单和日志、独立审查与root最终回执。成功仅证明本次受限文件字节摘要及顺序身份复核，不证明来源可信、已知发行版hash匹配、Python版本、ABI/import、依赖、Hermes隔离、模型准入或角色体验自然度。W1/M1/Schema/发送门禁不变。
