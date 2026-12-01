# 隔离 Hermes 输入与退出查验卡

当前能力见[STATUS](../STATUS.md)，原诊断与输出预算见[启动诊断卡](RR-HERMES-STARTUP-DIAGNOSTICS.md)。

通过独审及fresh PREEXEC后，由唯一执行者运行私有 `run_gateway_cli_runtime_v52.py` 一次。它仍使用固定隔离 Profile、真实 PTY、原 ACK/render/PID 输入就绪门和受控 `/quit`；无聊天输入。已有 `.started` 不得重放。

本片只修复两个必要启动兼容点，并补齐拒绝来源：

- 在原 `prompt_toolkit` 固定源码 `_restore_sigint_from_ctypes` 内，让原 SIGINT 保存和finally恢复继续执行。只在当前CLI主线程及固定父调用处提供局部proxy；两个符号从既有 `PyDLL(None)` 取得而不全局缓存，原C原型保持。真正C调用同时受精确函数指针、SIGINT编号2、一次get及其原返回指针的一次set约束。无任意库加载、其他signal或通用FFI权限。
- 明确停用本测试进程中可选的模型选择器后台预热。固定程序源/code/module/globals认证后返回None，记录 `picker_prewarm_skipped`；不设置官方once Event、不造缓存或模型列表、不改变真实模型客户端。它是测试适配，不能宣称未适配的普通启动从不联网。
- 最初八个网络拒绝来源留在完整状态，最多四条稀疏事件保留公开祖先。事件在原计数自增前发出，因此该事件的base计数不能作为最终零请求结论。缺失输入预算首次拒绝的公开祖先也只尝试采集一次；原256上限、拒绝对象、存在性复核和内容零读取语义保持，失败也不重采。不缓存ENOENT、不增加预算。

实际核验应看 `startup_completion` 的源认证、两个symbol、get/set次数及恢复布尔；然后核原真实输入就绪、受控退出码、完整worker、业务before/after、网络/模型/submit/tool最终计数及清理。欢迎界面或部分字段不足以验收。所有原64KiB流、4096字节单条和32条上限保持。

合成fixture能证明本进程原SIGINT处理器得到保存/恢复，错误signal/指针/caller/thread/symbol被拒，以及可选预热停用不冒充cache成功；不能替代真实Hermes输入和模型体验。原V51两次被拒测试端点访问来自catalog预热，属于尝试字段，不是已发送模型回答请求，旧三次OTHER请求仍须独立定位。真正空工具集合与模型调用前统一预算仍是后续模型阶段的必要门，不能把已有18工具显示说成空集合。
