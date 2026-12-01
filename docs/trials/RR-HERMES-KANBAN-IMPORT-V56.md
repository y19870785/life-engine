# 完整前置链的导入诊断卡

当前能力见[STATUS](../STATUS.md)，具体范围见[任务书](../planning/RR-HERMES-KANBAN-IMPORT-02.md)。

最终独审后，唯一执行者单次运行私有`run_kanban_import_v56.py`。用户查看`KANBAN-IMPORT-V56-ACTUAL.terminal.json`及原双流：先核phase中原初始化链是否经过、对应source/window/initialized计数，再核`runtime.kanban_import.import_attempts`和真实completed；normal entry必须为false。旧V55标记不可重放。

真正达到目标后才分别核业务/config前后；未到达不能以外层config一致替代业务后验。拒绝保留原公开错误栈和新增禁止attempt计数，不能吞后PASS。此诊断不启动Gateway/CLI、不查询看板或调用模型；成功不证明自然退出、空工具集合或聊天就绪，也不倒签V54历史根因。
