# 预冻结召回基线02试用卡

当前进度见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-RECALL-BASELINE-02.md)。

## 案例与runner查验

打开私有目录`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-recall-baseline-02`，查cases-v1.json、ANNOTATION、B-CASES-CHECK、STATIC-CHECK及STAGE2-MANIFEST。可核8批/14题、开发8/保留6及每题语义期望。全部共享可见，不是严格盲测。

代码审核前仅复验替身单测。

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_baseline*.py' -v
```

这些单测使用FakeRun，检查坏hash/超预算/未批准案例零临时构造、源漂移、GAP保留、伪MET拒绝、检查数量和CLI关系，普通Temp为空目录。它们不测当前14题实际召回质量。正式代码审核后，按任务书另收两次真实合成基线原件。

## 观察与局限

实际结果应逐案显示desired/actual及遗漏/无关项，分开看执行完成、局部来源/render检查和质量GAP。其他安全phase未重跑，局部PASS不代表全面安全。q12混合多目标和中英，q06保留词面重叠，q13有实体锚点，竞争未含同名消歧；不能把分组当单因素实验。未执行Host、模型或自然度体验。
