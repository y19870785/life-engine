# 最终入口的导入诊断卡

当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HERMES-KANBAN-IMPORT-03.md)。

独审后由唯一执行者运行私有`run_kanban_import_v57.py`一次，核`KANBAN-IMPORT-V57-ACTUAL.terminal.json`及原双流。必须先分别检查原ctypes初始化/闭窗、`runtime.entry_executed=false`、`runtime.kanban_import`存在、真实import_attempts/completed及前后验证，不能只看退出类别。目标未达到或正常entry误执行都不能验收。

原socket/线程/写/SQLite/数据读拒绝与新增attempt终态门保持；不启动正常main/Gateway/CLI或主动看板查询/模型。诊断成功不证明自然退出或聊天，失败保原公开栈且不倒签V54。旧V55/V56 nonce及原失败证据均不得重放或覆盖。
