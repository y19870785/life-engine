# STATE-SELECT 本地试用卡



当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-STATE-SELECT-01.md)。私有目录为 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-state-select-01`。



在目录运行 `py -3.12 -B -X utf8 -m unittest discover -s . -p "test_state_guest.py" -v`，预期4项Guest局部测试通过。本轮修复后的实际结果为4项/0.190秒/OK，原始流与终态见REPAIR-GREEN。首版RED4个stub错误和GREEN14/0.250秒/OK为历史证据，原件已保存在R1-PRESERVED。FINAL-R2-MANIFEST.json索引修复候选，R2-PATCH-AND-RECONSTRUCTION.json绑定三artifact。



查看 test_state_guest.py 中真实SourceFS/_guard/_open_dir/read_source配合全OS替身的断言，可核72stat/96fstat、11初开+1file、12句柄各close一次，全部关闭后才从同buffer提取白名单。故障覆盖项目权限、祖先缺失、facts精确缺失、文件权限、漂移、短读、超预算、链接和close失败；仅明确facts缺失可分类STATE_MISSING。合成JSON展示无提交、坏结构、候选值及不跟读的区别。



FRAME-AND-CALL-PROOF.json逐字段列4096元数据包络，唯一路径字符串1024UTF8字节以6倍保守转义，总10240<16384。实际render超限、machine exit2、parser恰等于cap拒绝和新receiver的16384 cap均有对应测试。秘密哨兵仅存在合成测试输入，机器帧不含白名单外字段。



事实文件真实读取仍需新专项范围批准。完整有界facts缓冲仅在内存解析，证据只存白名单帧；本轮未读取任何Host facts、访问候选generation或运行模型。观察所属Home与未来隔离testHome分开，不能凭候选路径或文件摘要证明ABI、依赖可用或选择了环境路线。默认许可None，原H11消费许可不能复用。


本地代码审核提出 facts 元数据在全部close前已发布的阻断。原42件和CHANGES_REQUIRED及独立probe保存在R1-PRESERVED。R2将该赋值移至全部关闭成功后，目录close故障现在facts/selection均null；close成功后JSON坏仍可保文件摘要。新增修前回归真实RED为4项中1失败/.175秒，修后只运行Guest相关4项/.190秒/OK。原14项是历史整批结果，本轮未重跑14项或产品full。R2原件索引为FINAL-R2-MANIFEST.json，pin-only AST与三artifact纯重构见R2-PATCH-AND-RECONSTRUCTION.json。
