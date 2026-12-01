# RR-HOST-EXPERIENCE-01：独立 Hermes 记忆体验验收范围

这是供具体授权的执行范围，非开工许可。当前状态与证据只见[STATUS](../STATUS.md)。
本地包验证与真实Host、模型、渠道是不同层级，不以本合同替代任何未执行结果。

## 固定候选

私有候选包：`C:/Users/hechao/.codex/visualizations/2026/10/23/rr-package-smoke-01/rr-local-candidate.zip`。
SHA256：`027219ea831bbd74a0206db8ee5dc1615cd9618982b182ac2dbe1179ef2ebb3c`。
包内manifest摘要：`2bf44c956b22f9c3340f80b05fdd4b04facc04adc95fc712b86acc0b4f4b095d`。
源码来自未提交工作树；不能冒充干净main或全量逐行审查。
真实部署前必须核本轮全量终态及包/解压文件摘要；不允许边部署边改代码。
Provider继续依赖解压后的package/runtime，不能删除该目录。

## 建议隔离目标（PROPOSED_NOT_VERIFIED）

以WSL内`/home/hechao/life-engine-rr-validation/rr-20261023-01`为唯一新建基目录：

- `hermes-home`：独立HERMES_HOME。
- `hermes-home/profiles/rr-recall-20261023-01`：新测试Profile，只加载本候选provider。
- `soul-store`：全新测试Soul/store，不共享dongxue、Default Home或其他既有数据。
- `packages/<archive-sha256>`：保留冻结解压包。
- `evidence`：只存脱敏回执、哈希及合成用例结果，不写凭据。

这些路径仅是提议，未访问或证明不存在。若目标已存在、当前用户/路径不符或有越界链接，
停止并报告，不清空、不复用、不覆盖、不自动换另一目标。

## 授权后的阶段与停止门

1. 先做无模型预检：验证Python 3.11+、Hermes入口/版本与依赖、HERMES_HOME及Profile真实解析，
   确认日志/会话/插件/任务/数据均隔离于上述目录。不得触发生产bootstrap修改、下载依赖或写Default Home。
2. 只在新目标安装冻结provider并核副本哈希；不运行角色卡导入/W1钩子，不改M1或Schema。
   证明Agent工具集为空，不加载其他插件、MCP、渠道或后台调度；若无法证明，停止`UNKNOWN`。
3. 模型只可沿用已配置并经预检确认的默认端点与模型，使用Host既有正常凭据解析，
   不读取/导出密钥，不复制生产.env，不新建计费配置。新隔离环境无法安全取得凭据时停止，不扩大范围。
4. 至多三会话、五次实际模型API请求（包括自动重试/工具轮），只用合成角色、地点和对话。
   调用前须证明可计数和约束实际请求/重试；不能证明上限时不调用模型。
   不自动追加请求、切换模型、提高额度或修补Hermes来绕过依赖/隔离门。
5. 观察：合成扮演经历登记→结束/切会话→新会话明确追问→无关话题→未提供细节。
   分开记录插件加载、钩子触发、Core持久化、实际注入、模型回答；回答不是存储权威。
   自然度仍是有限观察，未观察项不记通过。

`REAL_SEND=NO`：不发Telegram/Discord/微信或任何渠道消息，不建定时消息，不重启生产Gateway。
本范围不允许访问/改写产品Soul真源或在既有Profile试运行。

## 回滚与报告

只停止本次启动的测试进程，不碰生产进程。失败保留隔离目录与证据，不自动递归删除。
移除测试provider配置只能在新测试Profile内进行，保留原文件备份；绝不改现有Profile的配置。
模型/Host失败标`UNKNOWN`、`HOST_DEPENDENCY_GAP`或准确失败码，不以本地通过补写真实验收。
若需越出此范围、更换目标/模型或增加请求数，回到用户确认，不把一般自主开发授权当作准入。
