# H0只读检查器离线试用卡

当前状态见[STATUS](../STATUS.md)，范围与预算见[H0任务书](../planning/RR-HOST-PREPARATION-01.md)。
这是准备工具的离线验证，不是Hermes安装或模型体验。

## 亲手验证

使用本机Python 3.12，在私有交付目录运行：

```powershell
Set-Location 'C:/Users/hechao/.codex/visualizations/2026/10/25/rr-host-preparation-design-01'
py -3.12 -B -X utf8 -m unittest test_h0_inventory -v
```

测试使用合成文件系统、合成METADATA和模拟的Linux文件调用；不运行WSL或读取真实managed目录。
无需自行运行`h0_inventory.py`或复制到Hermes。实际H0读取须另获具名增量授权并核最终脚本摘要。

可检查的现象：

- 非法参数或uid/euid不符，在构造文件系统之前返回固定拒绝，不回显输入。
- 链接、错误类型、读取期间身份/大小变化得到明确UNKNOWN；身份失效不继续后续读取。
- 目录项先计预算再过滤，两个候选lib链共享预算；超预算不能把部分库存标为完整。
- METADATA内的URL、本地路径、非ASCII或未知字段内容不进入输出；依赖项最多保留严格验证的ASCII包名。
- 实际Linux后端缺少所需能力时不退回普通路径读取；中断不伪装为成功。

## 不能证明

FakeFS或模拟调用通过不证明Linux文件描述符、真实链接、权限、解释器或依赖已验证。
静态库存也不证明依赖可import、ABI、无恢复启动、Home隔离、凭据可用、工具/MCP关闭或实际请求上限。
未执行项保持NOT_EXECUTED，真实Hermes/模型/发送门禁均不由这张卡解除。
