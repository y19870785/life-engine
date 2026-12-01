# GENERATION-CFG 本地查验卡

当前进度见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-GENERATION-CFG-01.md)。私有目录为 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-generation-cfg-01`。

在目录执行 `py -3.12 -B -X utf8 -m unittest discover -s . -p "test_cfg*.py" -v`，核实际发现的test文件与对应终态来源清单。归档GREEN-FINAL记录本次14项/0.254秒/OK，RED保留4条新stub错误；这些数字描述归档版本，未来复验须看对应源码终态。三test文件及原始stdout/stderr、前后py摘要保存在日志中。

可观察真实SourceFS/_guard/_open_dir/read_source配全OS替身的91stat/110fstat、9目录+1file/10FD各close一次/read1。目录/cfg/fields/hint全部经过关闭门；close失败元数据为空，parse失败可留关闭后已确认元数据。仅cfg目标ENOENT分类CFG_MISSING，祖先或权限问题保持UNKNOWN。

合成cfg展示首条可用major/minor按物理LF顺序选取、冲突flag保首、ASCII128/truefalse、无hint、未知键重复拒绝、LFCRLF和U2028/U2029前置拒绝。检查机器帧中未知secret哨兵不出现。FRAME-AND-CALL-PROOF.json逐字段核4096包络，两字符串共1536，总5632<16384；仍有实际render超限降级exit2、parser等于cap拒绝及新dispatch cap验证。PURE-RECONSTRUCTION.json精确绑定完整Guest/receiver/invoker。

本轮只在本地替身上验证工具，没有读取真实cfg或访问bin/lib/解释器/PM。全cfg仅允许未来批准后在Guest内存有界读取，证据只存白名单帧；STATE旧许可已消费。版本提示只用于site路径，不能证明实际ABI、依赖可用或未来隔离testHome已选定。新root默认许可None，实际范围须另行批准与PREEXEC。
