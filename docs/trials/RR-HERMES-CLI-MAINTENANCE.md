# CLI 启动维护预检试用卡

当前能力与执行进度见 [STATUS](../STATUS.md)，具体输入见[维护预检输入表](../planning/RR-HERMES-CLI-MAINTENANCE-PREFLIGHT.md)。

## 怎样亲手验

在私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01` 运行 `py -3.12 -B maintenance_preflight_v2.py`。默认只显示 `DISABLED`，没有 Host 访问。

实际观察使用审核后的 `run_maintenance_preflight.py`。先核对 `MAINTENANCE-PREFLIGHT-V2-MANIFEST.json`、独审件及单次 marker。存在 `MAINTENANCE-PREFLIGHT-ACTUAL.started` 时只收取已有 raw 与 terminal 原件。

## 能观察到什么

`metadata` 列出七项固定目标的元数据。`claims` 只记录定点单层枚举是否完整与匹配数量，达到 256 项时保守返回未知。`early_recovery_clear`、`pause_recovery_clear` 与 `recovery_no_pending` 保留各项独立证据。

本次实际 caller 强制安装 identity 为未知，bootstrap 正文读取为 0。默认 `bootstrap` 应为 `UNKNOWN`，文件内容、Hermes 导入与模型请求计数均为 0。系统 Python 的过程最长 10 秒，输出保存上限为 16 KiB。

## 证据边界

结构完整的预检回执可以包含未知或待维护结论。它支持后续启动范围判断，CLI 输入就绪、隔离 Gateway 回环及模型体验须另验。保持原始 marker 与失败回执，后续取证使用新审核范围。
