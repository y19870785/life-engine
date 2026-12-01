# H11程序文本实际查验卡

当前进度见[STATUS](../STATUS.md)，固定范围见[具名提案](../planning/RR-HOST-H11-ACTUAL-PROPOSAL.md)，本地替身验证见[准备卡](RR-HOST-H11-PM-REVIEW.md)。

打开本机私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h11-pm-review-01`，核对USER-GRANT、B-H11-PREEXEC-CHECK、ROOT-H11-ACTUAL-INVOKER四份外层原件，以及ACTUAL/RUN-001的原始双流、终态和FRAME-RESULT。使用Get-FileHash核对ROOT-H11-ACTUAL-EVIDENCE-BINDING的22项绑定即可复核保存结果。

可观察到单次系统Python读取探针退出0、外层stderr为空，Guest实际帧67611字节。程序摘要为 `40b5fb014b07ad7c7187352bacb9b79581da4c1304d2e86768eb5dfd95a2ea2b`，文件27819字节，6目录、1文件、请求与内容各27819字节，关闭失败0，resources_closed=true。完整590行均未触发关键词替换，帧标记MATCHED_FOR_REVIEW、baseline_accepted=false。消费回执与原始调用标记保存了本次许可的使用记录。

ROOT-H11-SOURCE-RECONSTRUCTION可复核逐行文本加LF重建的27819字节及原摘要。代码行275–318描述已记录环境的选择和范围检查，453–516包含锁、恢复、租约、site.addsitedir以及进程路径修改。用户可在保存的JSON中按行号查阅这些分支。

规则中的实际候选取决于未观察的状态数据和路径。解释器、依赖、隔离和模型请求预算的实测结论仍须各自证据。HOST_CLEANUP_REPORTED保留探针报告的层级，独立Host全局清理观察为NOT_PROVEN。规则分析见A-H11-SOURCE-ANALYSIS，独审见B-H11-ACTUAL-CHECK/REVIEW及B-H11-SOURCE-REVIEW，root复核见ROOT-H11-ACTUAL-VERIFICATION。
