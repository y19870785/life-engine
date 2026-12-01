# H10单次只读实际查验卡

当前进度见[STATUS](../STATUS.md)，批准范围见[具名提案](../planning/RR-HOST-H10-ACTUAL-PROPOSAL.md)。本卡用于核对已保存原件，无需重新执行探针。

打开本机私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h10-selector-01`，先核明确批准、AUTHORITY-RESOLUTION、B-H10-PREEXEC-R2-CHECK，再查 `ROOT-H10-ACTUAL-INVOKER` 的四份外层原件及 `ACTUAL/RUN-001` 的帧、双流与终态。可用 `Get-FileHash -Algorithm SHA256` 对照 `ROOT-H10-ACTUAL-EVIDENCE-BINDING.json`；只检查Windows本地保存材料。

应观察到固定系统Python读取探针仅运行一次：bootstrap摘要匹配旧值，PM摘要为 `40b5fb014b07ad7c7187352bacb9b79581da4c1304d2e86768eb5dfd95a2ea2b`，与旧基线不同。帧原因为 `SOURCE_CHANGED_REVIEW_REQUIRED`，片段为null；外层exit2及UNKNOWN/CAPTURE_INCOMPLETE保留各自含义。

计数为11目录、2文件、请求及内容各57192字节、关闭失败0、resources_closed=true。INVOKER-ATTEMPT与消费回执证明本次许可已消费，不能用原脚本重试。没有导出预定77行，当前材料不能说明新版PM具体选址规则。

Windows进程收尾结果不能证明Host内部清理，仍为HOST_CLEANUP_NOT_PROVEN。此次没有启动Hermes、访问模型或真实发送，也不证明依赖、解释器候选、隔离与自然度。独立实际证据审核见B-H10-ACTUAL-CHECK/REVIEW，分析见A-H10-ACTUAL-ANALYSIS，root复核见ROOT-H10-ACTUAL-VERIFICATION；审核通过表示这次停止证据可信，范围结果仍UNKNOWN。
