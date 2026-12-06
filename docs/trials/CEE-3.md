# 试用卡：CEE-3 对照实验框架

本片交付可复现的实验框架：四组矩阵、屏蔽重放、结构化结果与汇总。
**已跑真实小样 32 次（No-Go）**；但框架 v1 有假阳性/假阴性，结论见 [CEE-3-REPORT](../evidence/CEE-3-REPORT-2026-12-06.md)。dry-run 只验证流程。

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
