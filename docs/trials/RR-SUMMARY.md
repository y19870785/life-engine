# 摘要摘录覆盖试用卡

当前状态只见[STATUS](../STATUS.md)，规则和兼容边界见[摘要切片合同](../planning/RR-SUMMARY-01.md)。
下面使用并清理临时合成数据，不读取真实 Soul，不调用 Host、模型或发送渠道。

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_summary.py' -v
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_summary_quality.py' -v
py -3.12 -X utf8 -B tools/roleplay_recall_eval.py
```

可观察到：长批次保留首个有效摘录、最近 USER_REPORT 和 MODEL 摘录，并按原追加位置覆盖部分中段；
至多六条，每条仍是单条原文的完整 `_excerpt` 返回值，按选中原序输出。
不按时间重排，不生成或跨记录拼句，不删否定词、不改说话者。源类型只是元数据，不证明真实发言身份。

按最终有界摘录的精确文本去重；同文锚点不重复占位置，也不证明双方都说过。
折叠空白或相同截断前缀可能合并不同完整事件。去重不减少整批轮次统计或游标消费范围。
字节边界保持原限制，保证合法 UTF-8，不承诺完整句子或完整字形。

新策略自身写 Soul 成功、游标写失败后重试仍复用原回执；旧策略曾提交不同摘要而游标未推进时，
升级重试会明确报服务错误 `MemoryIdempotencyConflict`，Soul 记录、集合 revision、审计与游标不再变化。
手动 CLI 仍安全报告失败，不把它当没有新轮次。重试不能自动修复这类旧批次冲突，
本片不清游标、不换 identity、不重写回忆，也不提供旧数据恢复或迁移。

不能证明：识别“重要事件”、自然摘要、全部经历留存、因果或指代消解。
最早/中段可能只是问候，长批次必然遗漏；固定语料三片段全部保留只是局部证据。
检索同义改写、真实 Host/模型体验、人工自然度与跨进程提交原子性仍不由本卡证明。
