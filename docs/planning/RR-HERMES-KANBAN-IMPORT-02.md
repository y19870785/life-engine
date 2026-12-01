# Hermes 导入诊断：保留完整初始化链

当前能力见[STATUS](../STATUS.md)。沿用[原import-only范围](RR-HERMES-KANBAN-IMPORT-01.md)，此次修复探针入口接线，不放宽 ctypes 或任何既有拒绝。

V55末尾重设guest.hooks，丢失原初始化包装链，实际在RUNTIME_PRECHECK即拒绝，目标导入尝试为0。V56只在原runtime worker设置底层hook的位置换成导入探针；其后所有原installer调用、包装顺序及原runtime argv完整保留，末尾安装器只初始化拒绝ledger。看起来仍是原argv不代表执行main；底层入口是导入探针，normal entry必须仍为false。

要求静态精确派生、整条installer顺序及真实 ctypes/bootstrap 包装器到新底层入口的组合测试；原source pin、初始化窗口、单次符号事件和拒绝断言不改。新nonce、manifest和最终独审门通过后，由root唯一执行`run_kanban_import_v56.py`。试用见[新诊断卡](../trials/RR-HERMES-KANBAN-IMPORT-V56.md)。
