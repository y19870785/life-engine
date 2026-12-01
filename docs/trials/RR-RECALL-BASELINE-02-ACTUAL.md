# 召回基线02实际结果查验卡

当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-RECALL-BASELINE-02.md)，本地runner替身验证见[离线卡](RR-RECALL-BASELINE-02.md)。

打开私有目录`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-recall-baseline-02`，查B-CASES-CHECK、B-RUNNER-CHECK、两份BASELINE-01/02-TERMINAL和原始stdout.json/stderr.bin，再核DOUBLE-RUN-CHECK与FINAL-MANIFEST。无需重跑即可复核来源和结果。

两次真实本地合成查询各exit0、stderr空，原始报告相同，SHA为`1ba65a4312a342126bab4842f803dbd14139fb58e945fd2779f3f184ff045cd3`。可观察14题9MET/5GAP，q04/q05同义漏召回，q12漏b07，q09/q10共享套话负例出现不相关注入。总prompt5029字节，每次11个fictional_source和14个render_boundary检查通过。各次进程前后187源、case及runner摘要相同。

ACTUAL-REPORT列逐案标签、分组及prompt大小。开发8/保留6共享可见，不是盲测。q12混合多目标与中英因素，q06保留词重叠，q13有名称锚点，不能从单题推断一般能力。其他五个旧安全phase未执行，局部检查无法替代全面安全、Host/模型或自然度验收。本片没有调整策略或标注。
