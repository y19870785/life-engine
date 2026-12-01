# H2零内容元数据离线试用卡

当前状态见[STATUS](../STATUS.md)，范围见[H2任务书](../planning/RR-HOST-H2-METADATA-01.md)。
本片终点内容读取预算为0，不计算文件摘要，也不增加旧H1的64MiB上限。

交付代码和测试冻结后，可在本机Python3.12执行：

```powershell
Set-Location 'C:/Users/hechao/.codex/visualizations/2026/10/31/rr-host-h2-metadata-01'
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_h2*.py' -v
```

测试只使用合成文件系统及模拟Linux调用。大文件正例仅提供虚拟size，不分配或读取对应内容。
不要运行默认payload入口；真实H2只读范围须另获授权并核完整payload摘要。

可检查：

- regular终点大小即使超过64MiB，仍能在链复核后返回类型/size_bytes；内容读取和hash调用为0。
- 非法大小、环路、未知目标、身份/大小变化、预算超限或关闭失败得到UNKNOWN，不能留下完整terminal_metadata。
- 固定预算仍约束目录、候选和readlink；未知原始目标、合成秘密和原异常不回显。
- 固定来源在非main私有namespace载入，旧H0/H1入口、内容方法和目录枚举不可达；完整payload与来源摘要绑定。

元数据成功只说明一次受限快照，不证明文件内容、Python运行版本、可import、ABI、Hermes依赖、
隔离启动、工具/MCP关闭、请求硬上限或模型体验。未执行的真实Linux和Host验证不得记PASS。
