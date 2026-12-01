# 查询焦点独立兼容门实际查验卡

当前能力见[STATUS](../STATUS.md)。本卡记录一次合成Core双例预检，材料位于 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-query-focus-01`。

## 亲手查验

1. 打开 ACTUAL-stdout.json，确认 execution.status 为 COMPLETED、decision 为 PRODUCT_CANDIDATE_REJECTED。
2. 查看 fixture_preconditions 两批均通过，cases 的 original.actual 分别为 g01、g02，candidate.actual 均为空，missing 分别保留对应目标。
3. 比较 raw_query 与 focus，两题FOCUSED_REQUESTS删除了唯一事件前句。英文剩第一人称追问，中文剩省略主语的顺序追问。
4. 核 ACTUAL-TERMINAL.json 的单次argv、exit0、stderr0及187源码前后SHA，与 ACTUAL-FINAL-MANIFEST.json 绑定原件比对。无需重跑实验。

应观察到有效原对照的两个正例退化，产品接入因此停止。prompt从932字节合计变0来自漏召回。6项局部fictional/render检查通过只说明本次有限边界。两合成批次共用本次新TemporaryDirectory，原/候选在同accepted记录上对照。

产品源码保持修前原样，其他安全phase及全量未执行；没有Host、模型、安装或自然度验收。本卡不授权重新运行固定实验或更改规则。实际证据终审以私有后续B回执和root绑定为准。

最终独立证据审核见私有B-PREFLIGHT-ACTUAL-CHECK/REVIEW，root复核见ROOT-QUERY-FOCUS-FINAL-VERIFICATION。质量拒绝不表示工具执行失败，产品策略保持修前原件。
