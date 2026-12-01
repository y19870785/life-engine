# 负面帧合成复验卡

依据[任务书](../planning/RR-HOST-SOURCE-CATALOG-NEGATIVE-FRAME-01.md)和[既有实际卡](RR-HOST-SOURCE-CATALOG-ACTUAL.md)，当前能力见[STATUS](../STATUS.md)。

在 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-negative-frame-01` 运行以下本地命令。

```powershell
py -3.12 -B -X utf8 -m unittest test_negative_transport -v
```

可观察冻结Transport.capture的真实控制流在FakePopen/流/clock下将exit2标记complete=false。新receiver联合receipt/cleanup/caps/count/time验证后，严格UNKNOWN空kernel合成帧可进真实H7 Store写入门，固定诊断保存后summary仍UNKNOWN。exit0成功路径和坏帧、otherexit、stderr、超时、读错、上限、清理失败、尾随、重复键、非ASCII、缺失矛盾receipt均有拒绝断言。

合成负帧为独立fixture，旧实际398B的内容仍无法确认。所有Popen/Native/文件Store目标由内存替身实现，普通测试解释器只加载私有可信代码与写证据。defaultNone、新root/task/ID、source pins和单次门见源码与局部回归。结果用于本地合同验证，实际Host诊断和清单仍需后续具名收证。

私有RED-TERMINAL记录修前1fail，FINAL-TERMINAL记录9项/.505s/exit0及原始双流、source前后和三artifact。FINAL-MANIFEST为候选来源清单，独立代码审待同B。直接用上面命令复验，证据runner的FINAL文件采用独占创建。


## R2回归

R1原卡及35项候选已保存。新局部复验可执行以下命令。

```powershell
py -3.12 -B -X utf8 -m unittest test_negative_r2 -v
```

可观察2434B合法合成帧由真实Transport读取3次，伪造为1次会拒绝。UTC回拨1秒而monotonic完整时，负帧仍可作为UNKNOWN诊断接收，monotonic收尾超期继续拒绝。原9+新2一次实际GREEN11项，来源见R2-FINAL-MANIFEST与R2-GREEN终态。样本由内存fixture产生，实际Host诊断证据另按具名流程取得。
