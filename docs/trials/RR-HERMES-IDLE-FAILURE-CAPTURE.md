# 闲退原异常查验卡

当前能力见[STATUS](../STATUS.md)，范围见[原采样任务](../planning/RR-HERMES-IDLE-FAILURE-CAPTURE-01.md)。

最终独审后，由root单次执行私有`execute_gateway_idle_v58.py`。查看`GATEWAY-IDLE-V58-ACTUAL.terminal.json`、完整原双流及执行回执：

- 先确认 `gateway_owned=true`、`client_started=false`，来源验证与单次采样标志完整。
- `idle_policy_capture`应只有固定code、201行caught_at、直接gate及有界公开源码栈；不应出现参数或自由错误文本。
- `UNKNOWN_DIAG_CAPTURED`仅表示采样成功；检查owned cleanup结果和实际清理前/后退出码，不能把清理退出当自然0。
- `complete_runtime_acceptance=false`、模型联合计数NOT_PROVEN均保留；中途快照不能替代终态验收。

原CLI证据复用，不再开CLI。本片不提供模型聊天入口，不主动查询看板；后续按采到的真实公开拒绝位置修必要兼容，不根据V57导入成功推定V54历史原因，也不重放任何旧标记。
