# 本地召回质量基线试用卡

当前能力与实施进度见 [STATUS](../STATUS.md)，任务依据见
[后续规划](../planning/ROLEPLAY-RECALL-NEXT-PLAN-2026-10-22.md)。

该工具只运行固定合成案例，每次新建并清理系统临时目录中的 store。
不读取现有 Profile/聊天/数据库，不接受真实数据根参数，不连接 Hermes、模型或渠道。
它用于看到已有行为与质量目标的差距，不修改召回或摘要策略。

## 亲手运行

在仓库根目录，PowerShell 与 Python 3.12：

```powershell
$report = Join-Path ([System.IO.Path]::GetTempPath()) ('rr-eval-' + [guid]::NewGuid() + '.json')
py -3.12 -X utf8 -B tools/roleplay_recall_eval.py | Out-File -Encoding utf8 $report
$code = $LASTEXITCODE
$r = Get-Content -Encoding utf8 -Raw $report | ConvertFrom-Json
$code
$r.execution
$r.safety.status
$r.quality.status
$r.quality.retrieval | Select-Object id,status,target_coverage,returned_count,off_topic_count,prompt_bytes
$r.quality.summary
```

只有实际执行完成且安全检查通过，退出码才应为0。**退出码0不表示质量达标**。
安全或执行失败应返回非0，并检查报告的失败代码，不要把不完整报告当作基线。

## 应怎样读报告

- `execution`：案例是否实际跑完。不是测试案例数量或体验分数。
- `safety`：候选、遗忘、虚构来源、权限与失败重试等边界的独立检查。
- `quality`：固定期望与实际结果的差异。`GAPS_OBSERVED` 是发现缺口，不能改名为全通过。
- `desired_labels` / `actual_labels`：语料预先给定的目标与实际召回标签；不使用随机内部ID比较质量。
- `target_coverage`：目标标签被找回的比例。目标为空时不适用，不解释为100%命中。
- `off_topic_count`：实际返回但不在该案例目标集合中的条数；无关查询目标为空，所有返回都计入。
- `prompt_bytes`：本次准备注入的文本字节量，不等于模型实际使用了多少信息。
- 摘要的片段保留和固定未知片段探针只验证这些合成例子，不能证明完整事实性或没有任何幻觉。

空查询在本语料里代表启动上下文，有独立的“最近若干条”期望；不能把这种返回和无关问题
混为一谈。多角色案例是同一个 Soul 的共享回忆，跨 Soul 的拒绝由另一安全探针检查。

报告里的来源摘要与语料hash用于复核被测版本，不是新的产品字段或存储Schema。
本地源码改变后，摘要与报告自然会改变；比较策略前后时必须固定同一份语料。

## 可重复性

再运行一次，读入第二份报告，比较 `semantic_sha256`。
同一源码与语料应得到相同的语义摘要；随机数据库ID、临时路径不应成为质量变化。
这不是整份SQLite数据库字节相同的承诺。

## 明确不能证明什么

该工具不评价自然度、真实模型理解、真实Host跨会话或SENT/ACK。
这些仍按[人工体验试用卡](ROLEPLAY-RECALL-EXPERIENCE.md)记录，未观察项不标通过。
本地基线暴露的问题应先形成最小反例，再单独实施策略改进；不降低安全拒绝来改善指标。
