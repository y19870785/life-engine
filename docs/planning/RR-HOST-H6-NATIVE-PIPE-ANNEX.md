# H6本地匿名管道验证附录

当前状态只见[STATUS](../STATUS.md)，父任务[H6](RR-HOST-H6-EVIDENCE-01.md)。本附录只补本机Windows ctypes/CRT匿名管道兼容证据，不修改已冻结H6行为或父任务的TASK_SHA。

## 窄范围

在当前Windows Python 3.12测试进程内调用os.pipe，写3个固定合成字节，使用候选NativePipes真实WinDLL/PeekNamedPipe检查available=3，再只读这3字节，复核available=0。关闭本次写端后验证BROKEN_PIPE归EOF。两个fd分别仅一次关闭，finally收尾。不创建文件/网络/额外子进程，不运行receiver授权入口或默认payload，不接触WSL/Host/ACTUAL/managed/Hermes/模型。脚本、候选receiver hash、实际argv与原始stdout/stderr/exit分别保存到Windows私有证据目录。

## 判据与限制

每一步断言与真实返回一致才记录通过；不支持/失败如实保存错误，不通过反复重试强凑。不得在available=0时read。该观察只能证明本机单进程合成管道与句柄映射，不证明WSL stdin文件重定向、跨进程传输、Host或绝对wall硬限。

API依据：[Microsoft PeekNamedPipe](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-peeknamedpipe)。保留同步handle在多线程应用可能阻塞的限制；本probe没有读取线程。

本附录由root做实际观察、独审代理核保存原件，无需用户审核代码；不改变原六门或真实Host的专项授权要求。
