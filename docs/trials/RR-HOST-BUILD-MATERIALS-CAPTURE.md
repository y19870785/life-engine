# BUILD-MATERIALS-CAPTURE 本地试用卡

任务与边界见[任务书](../planning/RR-HOST-BUILD-MATERIALS-CAPTURE-01.md)，当前能力只见[STATUS](../STATUS.md)。

在私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-build-materials-capture-01` 执行：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_capture*.py' -v
```

此命令仅运行普通本地Python测试进程。目标文件系统、WSL、NativeAPI与被测Transport均为替身，不会读取真实材料。不要运行 `host_payload.py` 的stdin入口或填入permit。

可观察：八种缺失组合精确计数；全present为76stat/99fstat，统一上界89/106；元数据/大小全批过门后才读、短读不重试、每FD关闭一次；关闭失败无来源/内核结果；同buffer在全close后评估；严格内外schema与16384/32768门；新dispatch/defaultNone/早claim和旧scope拒绝。快照不是跨三文件的不可变源码证明。

实际本地原始证据：`FINAL-stdout.bin`、`FINAL-stderr.bin`、`FINAL-TERMINAL.json`、`FINAL-MANIFEST.json`；首stub RED及多FD计数RED均原样保留。阶段GREEN日志属于各自源码，不代替最终绑定。

不能证明：Host文件存在/材料值、真实Python/tomllib能力、真实管道/权限/依赖闭包、不可变Hermes来源、可安装性或模型体验。没有BUILD_READY结论，没有真实许可；工具独审及精确新增授权前不执行真实采集。不运行历史全量或原内核旧测试来重复充数。


## R2局部修复复验

R1原卡与53项来源已在私有R1-PRESERVED保存；原12项日志仍是历史证据。R2针对B三项阻断新增 `test_capture_r2.py`，如需只复验修复：

```powershell
py -3.12 -B -X utf8 -m unittest test_capture_r2 -v
```

可观察裸依赖合法接收且None拒绝、不可能采样计数拒绝、初开未注册FD即时close失败准确计数且不重试。R2相关回归命令与精确来源见 `R2-REGRESSION-TERMINAL.json`，当前完整来源清单见 `R2-FINAL-MANIFEST.json`。不运行已写终态的 `run_capture_tests.py` 来覆盖R1回执。仍不能证明真实材料存在或环境可构建，也没有真实采集授权。
