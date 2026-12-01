# H9 单份 launcher 审阅材料试用卡

当前进度见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-H9-LAUNCHER-REVIEW-01.md)。

## 本地复验

打开私有目录`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h9-launcher-review-01`，查FINAL-MANIFEST.json、IMPLEMENTATION-REPORT.md及GREEN-FINAL-TERMINAL.json。核对完整Guest、receiver、惰性invoker实盘摘要与测试发现的三个test_h9文件。

在该目录使用Python3.12运行以下命令，可复验纯合成边界。临时目录只用于合成消费标记，被测Host与进程接口使用mock。

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_h9*.py' -v
```

观察LF空行保留、整行关键词脱敏、摘要变化或身份/关闭/读取失败无源码，以及512行触发整帧上限后UNKNOWN和exit2。另查默认许可为None、旧许可拒绝、合成失败消费后拒重入。原始RED和GREEN-01日志保留了骨架失败及首次接线错误。

## 证据范围

这些步骤验本地固定单文件读取合同与收证协议。实际源码输出须另有具名许可，当前默认入口返回PROPOSED_NOT_GRANTED。真实接收时应核对MATCHED_FOR_REVIEW、baseline_accepted=false、UNTRUSTED_PROGRAM_SOURCE、完整编号及脱敏标记。关键词规则覆盖有限，文本仍需独立人工或静态审阅。单份源码审阅材料无法证明依赖选址、Hermes启动或模型体验，实际范围与后续批准各自记录。
