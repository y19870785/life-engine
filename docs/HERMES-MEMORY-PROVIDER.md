# Hermes 记忆 Provider 接入

当前状态见 [STATUS](STATUS.md)；本文件保留接入方法与历史验证记录。
`REAL_SEND = NO`；不发消息、不改 Gateway、不动 Schema。

## 本地维护与验证入口

安装版本与仓库源码的验收范围请按[STATUS](STATUS.md)分别核对。
以下试用均使用临时合成数据，不因此获得真实 Profile、模型或产品数据的执行授权：

- [完整扫描](planning/RR-QUERY-COMPLETE-01.md)：超预算明确失败，不以部分数据推进汇总。
- [单轮字节边界](trials/RR-TURN-BYTES.md)、[游标校验](trials/RR-FLUSH-CURSOR.md)、[追加历史](trials/RR-FLUSH-APPEND.md)：不靠重置游标掩盖缺口。
- [词面召回](trials/RR-RETRIEVAL.md)：明确证据入围，无匹配不补无关记录。
- [摘要摘录覆盖](trials/RR-SUMMARY.md)：有界原文选择与升级未完成批次的冲突边界。
- [手动汇总冲突提示](trials/RR-FLUSH-ERROR.md)：固定失败码，不回显正文、不自动恢复。
- [汇总重试生命周期](trials/RR-FLUSH-LIFECYCLE.md)：历史回执不恢复隐藏内容。
- [配置失效保护](trials/RR-PROVIDER-CONFIG.md)：坏配置禁用，显式目标及兼容收紧规则。
- [手动汇总参数保护](trials/RR-FLUSH-ARGUMENT.md)：空目标预拒绝，参数错误只输出固定JSON。
- [冻结缓存核验](trials/RR-INSTALL-CACHE.md)、[安装路径参数](trials/RR-INSTALL-ARGUMENT.md)：坏缓存不修补，空目标不落当前目录。
- [Unicode词面边界](trials/RR-RETRIEVAL-UNICODE.md)：普通事件标点/符号不凑强特征，标签空白兼容单独保留。

合法编辑历史后的自动恢复、旧批次冲突恢复和人工自然度观察不由这些本地试用证明。

## 它做什么

把 Life Engine 的**角色扮演回忆录**接进 Hermes 的**官方记忆扩展点**，让每轮对话
可按明确词面证据召回自己过去扮演过什么；空白查询提供最近上下文，未命中时不补无关条目。
规则见[召回选择卡](trials/RR-RETRIEVAL.md)，安装版本范围见[STATUS](STATUS.md)。

用的是 Hermes 的 `agent.memory_provider.MemoryProvider`（`MemoryManager` 分发，
只允许一个外部 provider）。**不是** W1 那条改 `llm_request` 中间件的路线，
因此不依赖 W1 的 `persist_user` 钩子。Hermes 启动依赖、隔离及模型请求上限仍须另行验证，
不能由记忆扩展点存在推断整个 Host 可用；具体证据见[STATUS](STATUS.md)。

## 三个钩子

| 钩子 | 时机 | 行为 |
|---|---|---|
| `sync_turn` | 每轮结束 | 把 user/assistant 文本写进 Life Engine 的**角色扮演世界** |
| `on_session_end` | 会话边界 | 把本批轮次汇总成一条 **Soul 回忆录**（`fictional_shared_experience`） |
| `prefetch(query)` | 每轮开始 | 读 Soul 回忆录，加"这是角色扮演"边界后注入上下文 |

包装层隔离普通回调异常，按接口返回禁用或空读取；配置失效只给固定诊断。
这不表示维护工具应把失败伪装成成功，工具仍报告明确失败码。中断类异常不因此改为成功。

## 数据布局：一个 Soul，多个角色世界

```
~/.life-engine-hermes/
  install/         一个 Life Engine 实例
  state.json       Soul 作用域 + characters[key] → 该角色的角色扮演世界
  flush.json       characters[key] → 该角色已登记轮次游标
  host/            合成 Host 目录（不随 Profile 变化）
```

`character_key` 取自 Profile 目录名（`dongxue` → `dongxue`）。

因此：**每个角色卡 Profile 有独立的角色扮演世界，但共用同一个 Soul。**
退出任何角色后，Soul 都记得自己扮演过哪些角色。

旧版单角色布局（无 `version` 键）会在首次启动时**自动迁移**，已有回忆录保留。

## 安装位置

```
~/.hermes/profiles/<profile>/plugins/life_engine/
  __init__.py         provider 包装 + register(ctx)
  recall_service.py   Core 封装（不依赖 Hermes，可单测）
  plugin.yaml
  settings.json       runtime 路径 / 数据根 / 角色名 / auto_record
```

profile 的 `config.yaml` 增加：

```yaml
memory:
  provider: life_engine
```

> 注意：`-p <profile>` 时 Hermes 的 user 插件目录是 **profile 级**
> （`~/.hermes/profiles/<p>/plugins/`），不是 `~/.hermes/plugins/`。

## 多角色（cosplay 多个角色）怎么装

下列是接入参考，不能替代明确目标及范围的真实Host执行授权；本轮本地验证不执行这些安装操作。

每装一个角色卡 Profile，就在**那个 Profile** 里重复一次：

```bash
P=新角色 profile 名
SRC=/mnt/d/xiangmu/life-engine/integrations/hermes_memory
DST=$HOME/.hermes/profiles/$P/plugins/life_engine
mkdir -p "$DST"
cp "$SRC"/{__init__.py,recall_service.py,plugin.yaml} "$DST/"
```

`settings.json` 每个 Profile **必须写各自的角色名**（`root` 和 `runtime_path` 保持相同）：

```json
{
  "profile_home": "/home/hechao/.hermes/profiles/<目标profile>",
  "runtime_path": "/mnt/d/xiangmu/life-engine/runtime",
  "root": "~/.life-engine-hermes",
  "character_name": "新角色名",
  "auto_record": true
}
```

`profile_home`必须替换为该目标Profile的实际绝对路径，不能省略并依赖环境变量猜测。
共用`root`意味着共用一个Soul；需要不同Soul时应选择不同store，而不是只换角色名。

配置保护规则与适用版本见[配置试用卡](trials/RR-PROVIDER-CONFIG.md)及[STATUS](STATUS.md)：
已有settings须完整提供三个目标，坏文件/缺字段不从环境补齐；只有真正缺文件才接受
`LIFE_ENGINE_RUNTIME`、`LIFE_ENGINE_RECALL_ROOT`、`HERMES_PROFILE_DIR`三项完整显式环境配置。
不隐式选择默认store或`~/.hermes`。依赖部分手写配置/默认目录的用法需要先补齐配置。
`auto_record`只接受JSON布尔值；`false`保留读取并关闭轮次记录及会话汇总，字符串`"false"`无效。
失效原因由包装层`unavailable_reason()`提供固定码；修改配置后须创建新实例，不自动换目标恢复。

然后在该 Profile 的 `config.yaml` 加 `memory: {provider: life_engine}`。

所有 Profile 共用 `~/.life-engine-hermes`，`state.json` 会自动为每个 Profile
建一个角色世界。验证：

```bash
hermes -p 新角色名 memory status     # Provider: life_engine / available ✓
```

查看已登记的角色：

```bash
python3 -c "
import sys, os; sys.path[:0]=['/mnt/d/xiangmu/life-engine/runtime','/mnt/d/xiangmu/life-engine/integrations/hermes_memory']
from recall_service import RecallService
print(RecallService('/mnt/d/xiangmu/life-engine/runtime', os.path.expanduser('~/.life-engine-hermes'),
      os.path.expanduser('~/.hermes/profiles/dongxue'), '殷冬雪').characters())"
```

## 安装步骤（可复现）

**推荐：用安装器一步完成**（冻结 provider、写 settings、备份并追加配置、就地验证）：

```bash
python3 tools/hermes_memory_install.py \
  --profile-home '/home/hechao/.hermes/profiles/<profile>' \
  --character-name '<角色显示名>' \
  --runtime /mnt/d/xiangmu/life-engine/runtime \
  --root ~/.life-engine-hermes \
  --dry-run        # 先看计划，确认后去掉 --dry-run
```

输出里 `verify.available` 必须为 `true`，`characters` 应包含该 Profile 的键。

### 历史冻结包示例（供另行授权的 Host 侧接入参考）

历史入口冻结在 `~/life-engine-onboarding/memory-provider-<provider-sha8>/`：

```
memory-install          包装脚本（自带 runtime，不需要 --runtime）
package/runtime/        life_engine 运行时副本
package/integrations/   hermes_memory provider
package/tools/          hermes_memory_install.py
bundle-manifest.json    逐文件 SHA256、archive 摘要、source_state
```

下例 `69c76569` 是历史包，不含本轮可靠性/召回/摘要补丁。
新部署需另行冻结当次源码、清单和目标范围；不能用该历史摘要证明仓库新代码已部署。
历史调用示例：

```bash
~/life-engine-onboarding/memory-provider-69c76569/memory-install \
  --profile-home ~/.hermes/profiles/<profile> \
  --character-name '<角色显示名>' \
  --root ~/.life-engine-hermes
```

`source_state` 会如实写成 `WORKING_TREE_UNCOMMITTED`——冻结时这些改动尚未提交，
所以清单里的逐文件哈希就是可复核的凭据。

**手动配置参考**（复制当前源码，与历史冻结包的版本及校验流程不同）：

```bash
SRC=/mnt/d/xiangmu/life-engine/integrations/hermes_memory
DST=$HOME/.hermes/profiles/dongxue/plugins/life_engine
mkdir -p "$DST"
cp "$SRC"/{__init__.py,recall_service.py,plugin.yaml} "$DST/"
cat > "$DST/settings.json" <<'JSON'
{
  "profile_home": "/home/hechao/.hermes/profiles/dongxue",
  "runtime_path": "/mnt/d/xiangmu/life-engine/runtime",
  "root": "~/.life-engine-hermes",
  "character_name": "殷冬雪",
  "auto_record": true
}
JSON
# 备份后追加（若 config.yaml 已有 memory: 键则不要追加）
cp ~/.hermes/profiles/dongxue/config.yaml \
   ~/.hermes/profiles/dongxue/config.yaml.bak-life-engine-$(date +%Y%m%d_%H%M%S)
printf '\nmemory:\n  provider: life_engine\n' >> ~/.hermes/profiles/dongxue/config.yaml
```

验证：

```bash
hermes -p dongxue memory status
# Provider:  life_engine
# Plugin:    installed ✓
# Status:    available ✓
# life_engine (no setup needed) ← active
```

## 回滚

```bash
rm -rf ~/.hermes/profiles/dongxue/plugins/life_engine
cp ~/.hermes/profiles/dongxue/config.yaml.bak-life-engine-* \
   ~/.hermes/profiles/dongxue/config.yaml    # 选最近那个备份
rm -rf ~/.life-engine-hermes                  # 可选：删除回忆数据
```

## 已验证的行为（真实 Hermes + 真实模型，2026-10-19）

准备：往 store 种入一轮"我明天下午有个面试，有点紧张 / 别熬太晚，出门前吃点东西"。

**第 1 个会话**（`hermes -p dongxue -z "你还记得我上次跟你说的面试吗？"`）：

> "记得。……明天下午，面试。你亲口跟我说的，说自己有点紧张。
> 我当时回你别熬太晚，出门前吃点东西。**这两句我原样留着，别的我没替你补。**"

**第 2 个会话**（新进程，`"我们刚才聊到哪儿了？你还记得多少？"`）：

> "面试。明天下午。你跟我说有点紧张。……**我就记到这儿。
> 你没说是什么岗位，也没说在哪栋楼。** 我当时回你的话是——别熬太晚，
> 出门前吃点东西。这句我认。"

关键点：跨会话记住了；能说出**来源**；**主动声明知识边界**，没有编造。

写入侧同时验证：`rp_turns=4`（两批各 2 条）、`recall_count=2`、两批内容**无串批**。

## 已知限制

- **只在会话边界汇总**：`on_session_end` 不触发时不会产生回忆录
  （可用 `tools/hermes_memory_flush.py` 手动汇总，见[试用卡](trials/HERMES-MEMORY-FLUSH.md)；
  先退出共享 store 的会话，显式 `--accept` 才接受新回忆录）
- **召回是按时间+关键词**，没有语义检索
- **同一角色并发多进程不安全**：一次只开一个该 Profile 的会话
  （两个进程同时写同一个 store 会触发 generation fence）
- **回忆录不含完整对话**：每条轮次截断 1200 字节，摘要片段 180 字节 × 最多 6 条
- **不是真实发送**：没有渠道投递、没有 SENT/ACK
- `recall_status()` 返回 `None`，所以不会显示 "recalled N memories" 指示行

## 与 W1 的关系

W1（角色卡插件）改的是 `llm_request` 中间件，卡在 Hermes bootstrap 准备
`uv venv` 被测试工具拒绝（`persist_user` 不返回）。
本 provider 走官方记忆扩展点，不依赖 W1 的 `persist_user` 钩子；是否可用仍以已授权目标的
启动依赖、隔离和实际请求上限证据为准。历史安装验证不覆盖较新仓库补丁。
两者职责不同：`life-engine-character-card` 负责角色卡提示，`life_engine` 负责记忆注入；
具体 Host 上的同时加载仍需独立验证。

## 2026-12-03：摘要只收用户陈述（与 X2 对齐）

旧版把 assistant（角色）回复的片段也选进「期间记得的事」。实测真实归档的 5 条已接受回忆里，
4 条含模型原话——角色临场补写的细节因此有机会变成下一段的"共同记忆"。

现在 flush 的摘录**只从 user 轮次里选**：assistant 的动作、出图结果、台词都不进入回忆正文。
理由与 X2 一致：模型输出是候选数据，不是权威事实。

- 评测语料同步升为 tests/fixtures/roleplay_recall_eval/v2.json（v1 保留作历史），
  其 summary.desired_fragments 第三项由 assistant 改到用户侧。
- 真实安装：provider_version = 0a16adbe，已装进 momo 与 dongxue 两个 profile；
  旧插件目录备份为 life_engine.bak-20261203，旧回忆**未改写**（保留原样，可随时撤回）。

**怎么验**：在 Hermes 里聊一轮后结束会话，检查 ~/.life-engine-hermes/install/.../life.db
里新回忆正文的「期间记得的事」——每条都应能在本轮 user 消息里找到。

**不能证明**：不会降低摘要的信息量损失（只收用户侧会少记角色的动作结果）；
真实 Host 的自然体验仍需人工观察。