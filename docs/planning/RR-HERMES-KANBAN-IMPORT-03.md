# 导入诊断的最终入口写入验证

当前能力见[STATUS](../STATUS.md)。沿用前两份[import-only范围](RR-HERMES-KANBAN-IMPORT-01.md)及[完整前置链要求](RR-HERMES-KANBAN-IMPORT-02.md)，V57修复探针最终入口，不改变SDK或原拒绝。

V56仍有payload顶层直接赋值在runtime installer之后、ctypes wrapper之前将hook覆盖回正常main。实际entry=true、目标receipt缺失，被封闭传输门在socket创建时拒绝；不能宣称没有执行正常入口。V57保留原worker installer与argv，仅在该真实最终赋值位置换成导入叶子，保其后的原初始化包装链。

执行前须遍历完整payload及嵌入代码的hook赋值，并组合执行实际顶层赋值语句、原bootstrap/site/ctypes安装链、晚ledger初始化和实际探针；同fixture须能拒绝旧V56路由并通过新入口。只核installer调用顺序或单独worker函数不够。新nonce、冻结、最终独审后root单次`run_kanban_import_v57.py`；[新卡](../trials/RR-HERMES-KANBAN-IMPORT-V57.md)提供证据核法。
