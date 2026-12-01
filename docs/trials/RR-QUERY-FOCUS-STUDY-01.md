# 查询焦点配对研究试用卡

当前进度见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-QUERY-FOCUS-STUDY-01.md)。

在私有目录`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-query-focus-study-01`查cases-v1、SEMANTICS、CANDIDATE-RULES、R2审核及STAGE2-MANIFEST。12题包含中英前缀/末句套话负例、正向引用、事件前文加代词和多请求正例。旧打印机/A4稿及初审完整保留在PRE-REVIEW，不能作本版通过证据。

代码审前可复验私有单测。

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_*.py' -v
```

候选短文本单测检查规则、索引和回退。runner使用FakeEngine，不运行真实RecallService实验，普通Temp为空目录。可观察未批准输入零构造、缺夹具零查询、正例受损或旧v1不兼容拒绝、质量REJECTED与执行错误分层等控制流。

正式代码审核后另收固定原/候选比较，逐题查focus/reason与标签。accepted正文缺套话/物件/位置必须停止，不得把缺夹具视为无误注入。候选所有初步门通过才需旧v1 retrieval兼容。结果最多支持固定故事的配对干预观察及下一独立产品任务，不直接修改部署策略，不证明语义泛化、自然度或完整安全。数据共享可见，非盲测，Host和模型未授权。
