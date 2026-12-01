# STATE-SELECT 实际查验卡

当前进度见[STATUS](../STATUS.md)，观察范围见[具名提案](../planning/RR-HOST-STATE-SELECT-ACTUAL-PROPOSAL.md)，本地验证见[准备卡](RR-HOST-STATE-SELECT.md)。

打开私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-state-select-01`，核对USER-GRANT、B-STATE-SELECT-PREEXEC-CHECK、ROOT-STATE-ACTUAL-INVOKER四份外层原件，以及ACTUAL/RUN-001的双流、终态和FRAME-RESULT。可用Get-FileHash对照ROOT-STATE-ACTUAL-EVIDENCE-BINDING的22项绑定。

应观察到单次探针退出0，目标机器帧681字节，stderr为空。目录初次打开11次、文件尝试1次、请求及返回各753字节、关闭失败0、resources_closed=true。facts摘要为 `dcf45ad2ee54f261ebf83274f31c4eb1535782c715b576c6a96b52411b31975d`。

帧中的selection给出所属安装的一个generation/venv候选，标记CANDIDATE_OBSERVED和candidate_verified=false。用户可查看packages、venv的类型及environment的存在性、类型和路径值。完整原JSON的持久化范围为零。消费回执和调用标记保存了本次许可的使用记录。

此次观察确认状态记录可提供候选值。候选目录身份、pyvenv.cfg、实际解释器、ABI与依赖可用性仍待各自范围的验证，未来隔离Home的实际选择也须单独绑定。HOST_CLEANUP_NOT_PROVEN保留原报告。实际独审见B-STATE-SELECT-ACTUAL-CHECK/REVIEW，分析见A-STATE-ACTUAL-ANALYSIS，root复核见ROOT-STATE-ACTUAL-VERIFICATION。
