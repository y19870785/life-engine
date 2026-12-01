# 构建材料内核本地试用卡

当前进度见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-BUILD-MATERIALS-01.md)。私有目录为 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-build-materials-01`。

在该目录运行 `py -3.12 -B -X utf8 materials_demo.py`，只评估内置合成bytes。观察decision为MATERIALS_INCOMPLETE，requires_python_relation为LITERAL_DIFFERENT，compatibility与source_snapshot仍NOT_PROVEN，pm_lock为opaque。合成秘密哨兵不出现在输出里。字面不同不表示约束不兼容，三个文件能解析也不会产生BUILD_READY。

本地单测命令为 `py -3.12 -B -X utf8 -m unittest discover -s . -p "test_materials*.py" -v`。核对应源码与日志，不把历史数量当新版本固定条件。本次归档RED为7条stub错误，最新GREEN-BOUNDARY为9项/0.082秒/OK，原始双流/时间/源码前后SHA齐全。先前GREEN-01的两处regex字面SyntaxWarning已用raw字符串修正，旧流保留。预算测试显式assert_not_called核hash/decode/parser零调用，所有sha为null。

OUTPUT-ENVELOPE-PROOF.json给出逐顶层字段包络，固定预留6144、变量ASCII6720，总12864<16384；实际编码恰等于cap拒绝并清observations。FINAL-MANIFEST.json绑定源码、测试、设计、原终态及demo输出。DEMO-TERMINAL记录单次内置示例exit0、stderr空，不涉及真实文件。

本片只有纯字节内核。函数调用图的文件/网络/进程/import入口替身检查不代表整个Python解释器无标准库加载IO。解析前只有bytes/编码/原行/词法门，精确树限制在解析后，未承诺硬内存或wall限制。安全字符子集也不等于通用秘密检测。

没有读取真实三声明文件、Host采集器、跨边界原文传输、安装、来源清单或实际依赖闭包结果。后续采集器和Guest tomllib可用性均需单独证明；本卡不授Host读取或构建权限。
