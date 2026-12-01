# H1链接检查器离线试用卡

当前状态见[STATUS](../STATUS.md)，边界见[H1任务书](../planning/RR-HOST-H1-LINK-01.md)。
这张卡仅用于准备工具的合成验证，不授权真实readlink、终点内容读取或Hermes运行。

## 亲手验证

交付目录具备最终代码、builder、payload及测试后，在Python3.12中执行：

```powershell
Set-Location 'C:/Users/hechao/.codex/visualizations/2026/10/31/rr-host-h1-link-01'
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_h1*.py' -v
```

测试只注入合成文件系统或模拟Linux调用，不运行WSL，不访问真实managed前缀。
不要直接执行payload默认入口来“试一下”；真实执行需另获具名H1范围授权并核最终完整payload摘要。

可检查的现象：

- 同bin具名相对/精确绝对链和直接常规终点能产生合成摘要，成功前已复核整条链。
- 环路、未知名字、`./`、`..`、额外目录、外部目标、非ASCII或控制字符得到固定拒绝，不访问拒绝目标。
- 候选预算与readlink次数在操作前受限；文本长度只是预stat及返回后的接受门，不冒充syscall字节硬cap。
- 祖先、链接或终点变化，以及读后重核失败，停止整次；首次常规终点身份必须与被hash的fd一致。
- finally显式尝试关闭资源；关闭失败时仍收尾其余句柄、不重试fd，结果为UNKNOWN而非完整成功。
  未知原始目标及合成秘密哨兵不进入输出。
- 完整payload由固定H0 base与H1扩展确定性组装；任一来源改变会破坏摘要绑定，H0库存入口不被调用。

## 不能证明

离线通过不证明真实Linux链接、权限或解释器已验证。
H1即使实际读到链与文件摘要，也不证明Python运行版本、可import、ABI、Hermes依赖满足、
启动隔离、工具/MCP关闭、凭据可用、五次实际请求上限或模型自然度。
快照复核不是跨文件原子事务、永久不变性或完整OS沙箱证明；产品安全拒绝和Host门禁保持。
