# SOURCE-CATALOG 纯合成试用卡

依据[任务书](../planning/RR-HOST-SOURCE-CATALOG-01.md)与[M1设计](../planning/RR-HOST-SOURCE-SNAPSHOT-DESIGN.md)，当前能力只见[STATUS](../STATUS.md)。

在 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-01` 运行：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_catalog*.py' -v
py -3.12 -B -X utf8 catalog.py
```

均只运行普通本地测试解释器及硬编码合成Fs。`catalog.py`没有OS/Host适配或正文read/hash接口，不接受真实源路径。Fs回调是本片受控合成协议，不能把其返回的UID/device/身份值当真实信任证明；不要接上未经独审的真实适配器。

可观察：`pkg/__init__.py`、`_compat.py`保留，`__pycache__`等排除且不stat/进入；有限DFS排序；所有返回条目含排除项计费；低cap、非法路径、碰撞、身份/并发变化、iterator/open/close错误均固定失败且rows为空，关闭失败仍清理其它租约。codec拒绝重复键、非finite、bool计量/未知字段、超限与矛盾关系；manifest严格<1MiB、summary<16384B，输入长度门在JSON前。

正常结果也只是SOURCE_SUBSET、来源INCOMPLETE、build NOT_PROVEN、SYNTHETIC_PROTOCOL_ONLY。名称类别/排除不是secret识别保证，不得据此声明完整源码、安全披露或Host就绪。未来真实祖先/身份/逐IO、受限传输、单次默认禁用运行器、名称披露批准、正文归档和构建均未在本片实现。

原始证据见私有 `RED-*`、`GREEN-01-*`、`GREEN-02-*` 和 `FINAL-*`；演示 `DEMO-*`。FINAL实际10 tests/exit0与demo exit0，精确源码、argv/时间及双流SHA见终态；首两轮接线/路径处理失败未覆盖。`FINAL-MANIFEST.json`汇总冻结来源。日志写入器拒覆盖旧终态，不要重复运行 `run_catalog_tests.py` 来覆盖原件；直接用上面复验命令即可。未运行产品full、Host、网络、模型或安装。


## R2局部复验

原10项及demo属于R1源码，原卡已在R1-PRESERVED留存。R2修复B两族阻断后，实际一次运行新增2项加原10项，终态见 `R2-GREEN-TERMINAL.json`：12项/exit0。只查新修复可运行：

```powershell
py -3.12 -B -X utf8 -m unittest test_catalog_r2 -v
```

可观察最后一次metadata或cleanup后超过deadline仍拒成功、租约清理不漏不重；不可能的零root/目录多于row/无regular却有size/峰值0等成功计量被manifest和summary共同拒绝。summary仅粗关系，逐row证据仍需manifest；3D+4rows是本合成协议计数，不是实际OS轨迹。当前来源见 `R2-FINAL-MANIFEST.json`；没有新增Host/适配/许可。
