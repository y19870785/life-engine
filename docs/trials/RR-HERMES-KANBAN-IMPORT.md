# 依赖导入诊断卡

当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HERMES-KANBAN-IMPORT-01.md)。

独审及fresh执行门后，唯一执行者运行私有`run_kanban_import_v55.py`一次。用户查看`KANBAN-IMPORT-V55-ACTUAL.terminal.json`及对应原双流：`runtime.kanban_import`中应有明确attempt/completed、原业务/config before/after；正常entry应未执行。拒绝时核公共错误类别和原公共栈，不记录参数、凭据或业务内容。

这一次不打开聊天界面，也不主动查询看板；任何失败或上限触发均保留UNKNOWN。不能把受控import的拒绝自动认定为V54的历史根因，也不能把导入成功当作正常退出或聊天验收。后续仅按实际必要兼容证据修复并复审。
