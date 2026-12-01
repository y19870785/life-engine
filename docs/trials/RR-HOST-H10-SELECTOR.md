# H10 两文件规则与固定行窗试用卡

当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-H10-SELECTOR-01.md)。

## 亲手复验

打开私有目录`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h10-selector-01`，查FINAL-MANIFEST.json、PROVENANCE.json和GREEN-FINAL-TERMINAL.json。核对三个完整artifact实盘摘要、三个test_h10文件及原始日志来源绑定。

在该目录用Python3.12运行以下纯合成测试。

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_h10*.py' -v
```

可观察bootstrap独立5目录、PM独立6目录，总11；文件尝试2；两hash及所有关闭通过后，从同次PM缓冲取固定77行。首次摘要变化会在bootstrap即停，目录计数5，片段为空。检查单64KiB/总128KiB、短读/身份/close拒绝，编码与控制字符、单行/双总量/整体输出限额，以及旧H7/H8/H9许可拒绝和合成失败消费后的重入拒绝。

## 可观察与证据边界

测试使用FakeFS、真实冻结SourceFS方法的全部os替身、FakeStore/FakeTransport；普通临时目录只保存合成marker。默认完整入口无live permit，返回PROPOSED_NOT_GRANTED。未来具名读取如获准，应核对两个固定摘要、11/2计数、77行编号、UNTRUSTED_PROGRAM_SOURCE与脱敏标记，再单独审阅选择字段。关键词规则覆盖有限，字段被脱敏或窗口不足时继续未解决。

这些材料无法证明当前选中的venv、依赖可用、3.14.9解释器身份或Hermes体验。源码不作为执行、路径访问或许可。真实两文件只读与片段保存须另有具名范围批准，旧消费许可保持历史原件。
