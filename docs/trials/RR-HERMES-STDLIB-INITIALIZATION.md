# Hermes 标准库初始化试用卡

当前能力与验收结论见 [STATUS](../STATUS.md)。此卡记录后续加载工具的核对方法。

## 怎样亲手验

私有目录为 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01`。核对 `CTYPES-INIT-LOADER-MANIFEST.json`、独立审核件及未消费的新 marker 后，由执行窗口单次运行 `py -3.12 -B <私有目录>/run_ctypes_init_loader.py`。已有 `CTYPES-INIT-LOADER-ACTUAL.started` 时先收结果。

## 能观察到什么

在 `CTYPES-INIT-LOADER-ACTUAL.terminal.json` 检查 `ctypes_initialization`。源码摘要验证后，只在受守卫的固定标准库 import 窗口允许一次 `PyDLL(None)` 初始化事件，并核验实际标准库构造函数及模块初始化帧。成功或失败均关闭窗口，`window` 应为 `false`。其他库、符号查询、重复事件及窗口外调用继续使用原拒绝路径。

`diagnostics` 保留后续官方加载阶段、终止异常对应的公共事件分类，以及配置前后摘要。遇到新拒绝时先保存原件和具体事件。

## 证据边界

此前具体哪一条 Hermes import 触发 ctypes 初始化仍未证明。本工具显式准备已识别的固定标准库依赖。其结果只支持本次隔离加载观察，CLI 交互、模型回答、自然度和完整 ABI 仍须分别验收。本工具没有新增模型、业务轮次、汇总或 flush 请求。
