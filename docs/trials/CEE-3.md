# 试用卡：CEE-3 对照实验框架

本片交付可复现的实验框架：四组矩阵、屏蔽重放、结构化结果与汇总。
**v2 工具已交付，真实 v2 实验未跑**；dry-run 只验证流程。
v1 的小样（32 次请求，No-Go）见 [报告](../evidence/CEE-3-REPORT-2026-12-06.md)。

## v2 修了什么

- 夹具 `v2.json`：每包独立探题，探题给**可接受行动集**；
- 评分器 `cee/evaluate.py`：只做正向标签，不再用会误伤「不发消息」的反义词；
- A 与 A+ 真区分：A 是原始记忆，A+ 是等预算结构化摘要（带发言者）；
- B/C 上下文 = 一阶原话证据 + 认知段两段；
- 空上下文时 `changed_when_masked=null`，计入 `not_applicable`；
- 生成 `blind.json`（组别打乱）供人工盲评。

```powershell
py -3.12 -m cee.cli experiment `
  --fixture tests\fixtures\cee_eval\v2.json `
  --out "$env:TEMP\cee3-v2" `
  --dry-run
```

输出目录含 `results.json`、`summary.json`、`blind.json`。

**接真实模型**（需独立预算）：

```powershell
py -3.12 -m cee.cli experiment --fixture tests\fixtures\cee_eval\v2.json `
  --out "$env:TEMP\cee3-v2-real" --config $env:USERPROFILE\.life-engine-x2\cee-model.json
```


## 怎么亲手验（离线 dry-run）

```powershell
py -3.12 -m cee.cli experiment `
  --fixture tests\fixtures\cee_eval\v1.json `
  --out "$env:TEMP\cee3" `
  --dry-run
```

输出汇总形如：

```json
{"version":"CEE-3/v1","model_started":false,"probes":16,
 "changed_when_masked":0,
 "by_group":{"A":{"probes":4,"changed":0},"A+":{"probes":4,"changed":0},
             "B":{"probes":4,"changed":0},"C":{"probes":4,"changed":0}}}
```

`--out` 目录下会有 `results.json`（逐题答案与屏蔽重放）和 `summary.json`。

## 四组是什么

| 组 | 上下文 | 目的 |
|---|---|---|
| A | 普通摘要 | 基线 |
| A+ | 等预算摘要（同一段确定性文本） | 排除"提示更长"的伪增益 |
| B | CEE 认知（经历 X） | 认知层增益 |
| C | CEE 认知（经历 Y，方向不同） | 经历分叉 |

夹具含两个 family：`exception_weight`（例外的分量）与 `revise_judgment`（改变自己的判断），各 2 个探题。

## 接真实模型（需单独预算授权）

```powershell
py -3.12 -m cee.cli experiment --fixture tests\fixtures\cee_eval\v1.json `
  --out "$env:TEMP\cee3-real" --config $env:USERPROFILE\.life-engine-x2\model.json
```

会走 `x2_model` 的账本与上限。**本片没有执行**；真实结果、阈值判定、盲评都未做。

## 冻结

- 夹具：`tests/fixtures/cee_eval/v1.json`，SHA256 固定（见 STATUS / 提交说明）；
- 修改夹具必须递增版本号，不能原地改题。

## 能观察到什么

- 矩阵覆盖：2 family × 4 组 × 2 探题 = 16 次探针 + 16 次屏蔽重放；
- 屏蔽重放：同一题在去掉上下文后答案是否改变；
- 汇总只报结构指标，不替你判定"有增益"。

## 不能证明什么

- 没有真实模型输出，**不能**判断 CEE 是否优于 A/A+；
- 关键词评分与人工盲评都未执行；
- 预注册阈值（≥10pp、分叉 ≥80% 等）未被触发或验证。

## 边界

不发消息、不改 Schema、不碰 Hermes；`REAL_SEND = NO`。
