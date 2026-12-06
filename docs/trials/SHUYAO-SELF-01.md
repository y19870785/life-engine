# 试用卡：书瑶本人模式（SY-1）

本片交付**本地**的"她本人"对话入口：不载角色卡、不扮演，人设来自她自己的文字。

## 它是什么

- 人设：`shuyao-soul.md` + **`shuyao-chat.md`**（从她自述里取「我是谁 / 理想的一天 / 在意与讨厌 / 底线」四节，原文保留）；她的完整自述仍作为设计简报保存，但**不进每轮聊天提示**，避免她一直谈「真假」
- 关系卡：称呼 / 我最近 / 未了结 / 相处规则，整体 1KB 以内，可随时改
- 上下文：关系卡 + 最近 6 轮对话
- 模型出口：复用 X2 的受控出口（单一端点、三重预算、失败不写半轮）

## 怎么亲手验

1. **看关系卡**（不需要密钥）：
   ```
   py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --card-show
   ```
2. **写一条再回读**：
   ```
   py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --card-set recent "[下周三有面试]"
   py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --card-show
   ```
   应看到「我最近：- 下周三有面试」。
3. **聊一句**（终端里会提示粘贴 Key，输入不显示、不落盘；也可先设 `X2_MODEL_API_KEY`）：
   ```
   py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --say "我下周三有面试，有点烦"
   ```
   看三件事：口吻是不是她（短、结论先给）、会不会编经历、有没有用到关系卡。
4. **关掉重开接上**：再跑一句 `--say "面试那天你提醒我一下"`，看她是否记得上一句。
5. **清空重来**：`--reset`（关系卡保留）。

## SY-2：会话结束后的记忆提取

聊完一段后，可以让它**从你的原话里**挑出值得记的事：

`````powershell
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --extract        # 只看候选，不写
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --extract-apply # 写入关系卡
```

规则：

- 每条候选必须是**你原话里的逐字子串**；对不上的一律丢弃，并计入 `rejected`
- 三类去处：`facts` → 关系卡「我最近」；`open_loops` → 「未了结」；`preferences` → 「相处规则」
- 写入后下次对话就能看到；`--card-show` 可核对
- 撤回：`--card-set recent "[]"`（或对应字段），原始记录在 `facts.jsonl`

## SY-6：接进 Hermes（默认 profile）

已安装：`~/.hermes/plugins/life-engine-shuyao-self/`（全局插件，只对默认 profile 生效）。

它做什么：每轮把她的**聊天人设 + 关系卡 + 规则 + 笔记**注入提示（约 1.1KB），
`SOUL.md` 仍由 Hermes 自己加载，不重复注入。状态从 `~/.life-engine-x2` 读，
WSL 里是指向 Windows 目录的软链：`~/.life-engine-x2 -> /mnt/c/Users/hechao/.life-engine-x2`。

**已生效**：2026-12-05 21:08 重启后加载；21:12:25 日志验证中间件被调用、注入 1091 字节。
改关系卡/规则/笔记**不需要重启**，下一轮对话即生效。

```bash
systemctl --user restart hermes-gateway.service
```

验证方式（重启后）：在 Hermes 里问她"我们现在是什么关系"或"你还记得我最近在忙什么"，
回答里应体现关系卡/笔记内容，而不是泛泛而谈。

已验证的部分：插件在真实 Hermes 环境里 `is_default_profile()` 为真、`rewrite` 能注入、
`momo` profile 被跳过、状态文件缺失时返回 None 不打断对话。

**不能证明**：重启后的真实对话效果、注入是否与 SOUL 冲突、长期 token 影响。

## SY-4：有理由才开口（只出草稿，绝不发送）

`````powershell
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --draft    # 判断现在值不值得说
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --drafts   # 看历史判断
```

输出 0–2 条草稿，每条必须带：

- `text`：她要说的话（≤60 字，口语）
- `reason`：为什么是现在、为什么值得打断你
- `kind`：`followup`（跟进） / `share`（分享） / `greeting`（问候）

**没有值得说的就输出空数组**，并在 `silence` 写一句为什么不说。两条结果都算好结果。

草稿只写本地 `drafts.jsonl`，**不会发送任何消息**；你看完自己决定要不要用。

## SY-5：相处规则（带情境、可覆盖）

`````powershell
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --rules
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --rule "先听一会儿再说" --rule-when "我抱怨时"
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --rule-expire 2
```

规则不再是一串扁平句子，每条带**触发情境、来源、状态**（生效/暂定/已过期）。

- 改口：新条目会让旧条目变成 `expired`，不是两条并存
- 来源：写清是「原话」「card」还是「override」，你问"你怎么知道的"就有据可查
- **不做**亲密度/心情/精力数值——只记会改变相处方式的规则

## SY-3：她自己的那件小事

她自述里选的不是阅读，是**「记你的习惯，慢慢看懂你」**。这一片就把它做成可查的：

`````powershell
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --note-show
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --note "他问问题时喜欢先要结论，再要细节"
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --note-question "他说随便的时候，是真无所谓还是没说？"
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --note-topic "记你的习惯，慢慢看懂你"
```

规则：

- **只记真实观察**，不后台推进、不补写你没上线的日子
- 最多 20 条，最近 6 条进提示；她在聊天里可以自然带一句，但不念清单
- 全部在本地 `self.json`，可改可删

**已知没验证到的**：一次探针（你说「随便吧」）她给了具体建议，但没有主动带出"记下的观察"。
所以"她会不会自然提起"仍需多轮观察；本片只保证**记得住、查得到、进得了提示**。

## 调语气（不用改代码）

```powershell
py -3.12 -I -S -B -X utf8 tools\shuyao_daily.py --card-set rules "[跟我说话可以活泼点，多聊两句没关系]"
```

关系卡里的「相处规则」是**你的偏好**，比提示词里的风格约束更有效。

注意：她那句「这个我得查了才敢说，别让我瞎猜」是她自述里的原话（第 1 节的三个例句），
属于她自己的说话方式。要改口，应该请她自己改，而不是我们替她改。

## 能观察到什么

- 人设确实来自她自己的文字，不是我们编的；
- 关系卡改动立刻反映到下一轮提示；
- 对话记录在 `~/.life-engine-x2/self/shuyao/turns.jsonl`，重开后仍在。

## 不能证明什么

- **自动提取**：她不会自动从对话里记新事情（SY-2 才做）；
- **往事检索**：只有最近 6 轮，没有长期召回（SY-3/记忆卡后续）；
- **主动联系**：不会主动开口（SY-4）；
- **Hermes 接入**：本片只在本地，不碰她的日常入口；
- **对话里的无依据断言**：提示规则只能降低概率，不能保证（A5 的另一半仍未修）。

> 本段是 SY-1 交付时的口径；SY-2~SY-6 后续已合入，当前状态见 [STATUS](../STATUS.md)。

## 边界

不发消息、不建定时任务、不重启 Gateway、不改 Schema；`REAL_SEND = NO`。
