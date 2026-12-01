# 汇总重试尊重回忆可见性试用卡

当前状态只见[STATUS](../STATUS.md)，规则见[生命周期切片合同](../planning/RR-FLUSH-LIFECYCLE-01.md)。
下面仅创建临时合成 store，使用显式 Core Owner 操作制造重试状态，不操作真实用户数据。

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_roleplay_recall_lifecycle.py' -v
```

可观察到：回忆 candidate 已写、cursor 写失败后，若 Owner 隐藏该 candidate，
再次汇总并请求接受也不会恢复它；会在调用 accept_memory 前明确拒绝。
candidate 模式同样不能把隐藏或已被替代的原候选当作 LIVE 候选报告成功。

已接受回忆的后继若后来隐藏、遗忘或被其他操作替代，旧 accept 回执也不会假报当前成功，
不会自动跟随新后继。其他操作接受/拒绝/替代的候选不借用汇总身份报告成功。
失败使用现有 `MemoryNotAvailable`；CLI 仍可安全返回原通用失败码。
失败时原始业务记录、集合 revision、operations 和 cursor 保持，RP 待处理轮次保留。

正常首次候选和接受，以及同策略 cursor 写失败后的合法重试继续复用稳定身份和回执，
不写重复回忆。candidate 通过 history=True 查看，不会进入正常召回；accepted 结果须正常可见、
为原候选的直接后继，并保留相同来源、虚构语义、kind、Soul scope 和精确受众。
源 World 不可用兼容仅限已有回执的重放/接受，首次新 create 仍须通过既有来源存在验证。

这是一条调用方重试策略，不修改 Core 允许可信 Owner 显式接受隐藏对象的既有能力，
也不声称跨用户权限绕过。试用前退出其他共享 store 会话；本片只保证单 store 串行操作，
不证明检查与写入之间的跨进程原子性。
没有补偿删除、清控制来源、换身份、恢复旧数据或真实 Host/模型/发送操作。
