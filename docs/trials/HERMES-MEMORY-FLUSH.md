# 手动汇总回忆录试用卡

项目当前状态见 [STATUS](../STATUS.md)。此卡只用系统临时目录里的合成数据，
不启动 Hermes、不调用模型、不发送消息。

## 亲手试用

在仓库根目录打开 PowerShell，用 Python 3.12 创建一个新的临时 store 并登记一轮合成对话：

```powershell
$trial = @'
import json, sys, tempfile
from pathlib import Path
sys.path[:0] = [str(Path.cwd() / 'runtime'), str(Path.cwd() / 'integrations/hermes_memory')]
from recall_service import RecallService
base = Path(tempfile.mkdtemp(prefix='lew-manual-flush-trial-')).resolve()
profile = base / 'trial-character'
profile.mkdir()
service = RecallService(Path.cwd() / 'runtime', base / 'store', profile, '合成试用角色')
service.remember_turn('user', '我们在角色扮演里找到了旧书店。')
print(json.dumps({'root': str(base / 'store'), 'profile': str(profile)}))
'@ | py -3.12 -X utf8 -B - | ConvertFrom-Json

py -3.12 -X utf8 -B tools/hermes_memory_flush.py --root $trial.root --profile-home $trial.profile --accept
py -3.12 -X utf8 -B tools/hermes_memory_flush.py --root $trial.root --profile-home $trial.profile --accept
```

第一次应输出 `FLUSHED`、非空 `memory_id`、`requested_canon_status=accepted` 和
`reality_status=fictional_shared_experience`；不会输出对话正文。
第二次应为 `NO_PENDING_TURNS`，不会再登记同一批回忆录。

读出实际保存的回忆录（另一个新进程）：

```powershell
@'
import sys
from pathlib import Path
sys.path[:0] = [str(Path.cwd() / 'runtime'), str(Path.cwd() / 'integrations/hermes_memory')]
from recall_service import RecallService
service = RecallService(Path.cwd() / 'runtime', sys.argv[1], sys.argv[2], '合成试用角色')
for memory in service.recall():
    print(memory.provenance.source_type.value, memory.provenance.reality_status.value)
    print(memory.content)
'@ | py -3.12 -X utf8 -B - $trial.root $trial.profile
```

应看到 `roleplay_recall`、`fictional_shared_experience`，正文说明
“这是一次角色扮演经历，不是真实发生过的事实。”

## 接受与候选

`--accept` 是本次调用的显式接受选择。省略它时只登记 `candidate`，
候选不会出现在正常召回里。候选已消耗本批轮次游标；之后重复运行 `--accept`
不会自动接受旧候选，旧候选应通过 Core 的显式接受路径处理。
`requested_canon_status` 只报告本次请求模式，不把参数推断成对既有记录状态的证明。

命令只打开已经初始化、登记过该角色的 store；拼错数据根或角色目录时返回
非零退出码和 failure code，不创建新 store、角色世界或迁移旧布局。
`--root` 显式选择 Soul store，角色键取 `--profile-home` 的目录名（最多64字符）；
不同路径但同目录名会选择同一角色键，不构成完整 Profile 路径的授权匹配。

若返回`MemoryIdempotencyConflict`，同一幂等身份对应了不同请求内容；
它不是“没有新轮次”，也不能单凭此码认定是升级造成。不要靠清游标或改身份重放。
合成复现、固定码白名单和不能证明的范围见[汇总冲突提示试用卡](RR-FLUSH-ERROR.md)。

## 使用边界

- 操作已有数据前，先退出所有共享该 store 的角色会话。当前不支持和 provider 并发操作。
- 本次试用不读取真实 Profile 配置，也不修改 Gateway、插件或生产数据。
- 本地回忆录写入与跨进程读取不能证明新的真实 Host 验收、摘要自然度或 SENT/ACK。
- 临时目录仅含本次合成数据；试用后可自行删除输出的临时目录。

自动反例验证：

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_flush.py' -v
```
