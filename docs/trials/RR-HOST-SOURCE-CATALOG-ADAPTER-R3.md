# ADAPTER R3：真实Store门的内存复验

任务见[适配任务](../planning/RR-HOST-SOURCE-CATALOG-ADAPTER-01.md)，旧卡作为历史见[本地R2卡](RR-HOST-SOURCE-CATALOG-ADAPTER.md)，当前能力只见[STATUS](../STATUS.md)。在私有 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-adapter-01`：

```powershell
py -3.12 -B -X utf8 -m unittest test_adapter_store_r3 -v
```

可观察真实继承H7授权哈希/allowed字段比较/start/guard和旧write（非Mock.allowed）走通；新固定LIST与FRAME-SUMMARY名及字节门可用，旧12名兼容，危险路径/其它新名拒绝；O_EXCL、partial-write/fsync和fdopen/关闭失败不重试。完整成功流程9个叶名落在内存，reader/Native/全部文件API/Transport均为替身，无实际Store文件、AUTH、ACTUAL或WSL创建。

新3+原12一次实际GREEN15项，原始R3-RED/GREEN终态、源前后及新artifact SHA见私有R3-FINAL-MANIFEST。Guest ed4ed79…保持，receiver/invoker已变，因此旧提案/默认模板暂待新代码审后root重绑，不运行它们。当前仍待B窄复审，不等于真实Host/名称披露许可；SOURCE_SUBSET/INCOMPLETE/正文0和所有原caps保持。
