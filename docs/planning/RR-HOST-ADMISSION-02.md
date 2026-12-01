# RR-HOST-ADMISSION-02 环境准入决策合同

本合同整理后续决策与验收条件，执行进度只见[STATUS](../STATUS.md)。本片只写本地文档，沿用既有具名授权及原前置门，本合同不新增或扩大权限。39de新候选、新环境安装、新production state写入及未覆盖的新数据对象读取等增量另行具名批准。依据[任务书](RR-HOST-ADMISSION-02-TASK.md)、[原体验范围](RR-HOST-EXPERIENCE-01.md)和[六门模板](RR-HOST-ADMISSION-EVIDENCE-2026-11-04.md)。原件摘要、日期和分析指针存于私有 `rr-host-admission-02/INPUT-BINDING.json`。

## 1. 固定对象与待决参数

| 参数 | 合同值或待决字段 |
| --- | --- |
| 唯一新建测试基目录 | `/home/hechao/life-engine-rr-validation/rr-20261023-01`，沿原合同。存在性、所有者、祖先及链接身份均UNKNOWN；存在即停，不复用/清空/自动换目录 |
| 拟隔离对象 | 基目录内 `hermes-home`、`hermes-home/profiles/rr-recall-20261023-01`、`soul-store`、`packages/<archive-sha256>`、`evidence`。本合同不新增创建授权；原已批唯一目标和027219安装沿用原范围及其前置门，新候选与新增环境改动另按范围批准 |
| 目标身份 | Ubuntu/hechao与UID1001只来自已有限定探针。未来体验进程的有效身份、canonical项目根、active Home、Profile真实解析另需绑定 |
| 旧候选及原权限对象 | archive `027219ea831bbd74a0206db8ee5dc1615cd9618982b182ac2dbe1179ef2ebb3c`，manifest `2bf44c956b22f9c3340f80b05fdd4b04facc04adc95fc712b86acc0b4f4b095d`。已有体验授权的对象绑定保留，仍受原前置门约束 |
| 建议新候选 | archive `39de97b51568d6fe393b1436f9af42fa3f424a3cfe0dcb1581e5b3866420a753`，manifest `35c6717c8d6c96c0231eaa7284887f0aeb4e5c85e40d9d99c02be45a4d11fb1d`。仅建议，不能继承027219部署或模型权限；采用需新绑定批准 |
| 模型与端点 | 仅原合同允许的已配置默认对象，实际身份与正常凭据解析UNKNOWN。不得换模型、建计费配置或复制生产.env |

新候选仍为未提交工作树内容绑定，HEAD不能替代包/manifest/安装副本摘要。已拒绝的FOCUS候选不并入候选包，不扩语法。本合同不重新打包。

## 2. 环境选择的两条分支

依据H11完整590行、27819字节观察40b5摘要与A/B审核。旧PM只有204条摘录，177同号相同、27在新行号+4相同，仅支持有限比较，不能称完整diff。H10 bootstrap f242匹配是另一顺序快照，不能推广为整个启动树永久稳定。

```mermaid
flowchart TD
 P[canonical项目根与active Home待定] --> A[dependency_home_root override/default]
 A --> I[installs / install_key / facts.json]
 I --> F[packages.venv.environment]
 F --> G[同安装environments约束与pyvenv.cfg]
 G --> S[committed_venv与site-packages候选]
 F -->|无已提交值| C[payload候选或缺环境拒绝]
 P --> R[store_root]
 R --> O[HERMES_RUNTIME_DIR / payload store / stamp]
 O --> B[部分fallback再查owning_home_root或default tools]
```

PM行20–38、275–318证明active Home决定facts路径；行41–91、211–250的owner-store借用不自动替换该facts根。隔离HERMES_HOME可能没有原安装的committed选择，不能直接断言借已有依赖可用。literal项目根的key `a02e489949921247`仅是本地字符串推导，需canonical身份成立。`selected_venv`有base fallback，`committed_venv`只退payload，二者须分开。

行372–411说明POSIX site-packages路径中的major/minor优先读取pyvenv.cfg，再取lib目录名称，最后回退caller版本。实际解释器ABI与依赖匹配仍待具名证据，不能拿launcher路径3.14.9或旧3.14.7回执代替venv身份。行453–516涉及recover_publication、lease、site.addsitedir及sys.path/环境改写；行126–147另有stamp删除/创建/写入。源码是UNTRUSTED_PROGRAM_SOURCE，匹配供审阅且baseline_accepted=false，不执行选择函数来代替取证。

## 3. 六门证据要求

| 门 | 已有材料可支持 | 进入体验前的最小通过条件 |
| --- | --- | --- |
| G1 目标/ABI/依赖 | H9入口指向新候选；H11选择规则完整；H7仅旧解释器标签 | exact canonical项目根、active Home及所选generation/解释器身份，匹配ABI的依赖闭包与必要启动读取有证据；import或启动仍须具名范围 |
| G2 数据隔离 | 原唯一目标提案、Provider显式配置保护 | 目标初始不存在/身份合法；HOME/Profile/store/日志/会话/插件/任务真实解析受控。恢复/lease/.pth或default回退的必要读写逐对象获准，越界即停 |
| G3 配置/凭据 | 旧解析摘录及dotenv风险线索 | 只用批准的Host正常凭据解析；直接审查不读/导出值、不复制生产.env。若隔离环境无法安全解析即停，诊断只保固定码和非秘密元数据 |
| G4 工具/后台 | 空工具合同和旧初始化缺口 | 实际注册表、插件加载、MCP初始化、渠道和调度证明满足关闭条件；不以空配置替代实际证据；仅加载获准provider |
| G5 硬请求预算 | 三会话、五实际API合同 | 所有调用路径发起前共用单账本，retry/fallback/工具轮/title/compression/辅助请求均计入；不能覆盖一条路径即零模型调用 |
| G6 候选/回收 | 两包对齐与来源全量原件 | 使用包得到具体部署批准、安装副本逐件核验、provider runtime路径保留；测试进程归属和收尾有界，失败证据保存，回收只限本次对象 |

这些是后续通过条件与证据索引，当前状态统一由STATUS维护。缺字段标UNKNOWN，合同选择标PROPOSED，不能把源码分支、mock、真实启动和回答互相升级。

## 4. 两条环境路线保持未选择

| 路线 | 前置证据 | 写入对象与授权核对 | 停止条件 |
| --- | --- | --- | --- |
| 复用已有依赖树 | 唯一facts/generation、cfg/ABI及site闭包；owner与active根区分；可在新Home使用的准确契约；bootstrap恢复/lease/.pth外部行为范围 | 原已批测试基目录及其配置/数据/证据沿原范围和前置门；如原依赖树或owner state需lease/lock/修复写入，增量必须逐对象单列专项批准，不能借“复用”授权生产写入 | 需改原state/恢复树且未批准、指向未知generation、ABI不符、Default数据回退、工具/预算不能封闭 |
| 新建隔离运行环境 | 依赖版本/闭包来源、构建入口及网络/下载范围、固定解释器身份、安装前目标身份、正常凭据解析可用性 | 仅批准基目录内的解释器/依赖缓存/venv/包/测试Home等精确子树；安装下载和环境创建要独立批准 | 安装器回退默认目录、越界缓存/环境变量、要求复制凭据、不可锁定依赖、超预算或需要生产重启 |

条件不足时不选路线。两轮围绕同一缺口仍无新增可决策证据，停止堆探针，汇总具体未决字段与两条受控准备范围交用户选择，不自动改目标或安装。

## 5. 下一最小观察与逐对象边界

先本地声明将采用的active Home和项目根，再为**一个**具名状态对象立新观察合同。尚不能给出唯一路径时，只列待决字段，不按源码引用扫描Home、manifest或stamp。

| 对象/字段 | 允许提出的输出 | 决定什么/权限边界 |
| --- | --- | --- |
| 拟定项目根、active Home及事实文件祖先 | canonical文字、UID/GID、类型/链接、稳定身份、size/mtime与读取前后快照 | 确定唯一facts定位是否成立；不是运行PM函数或自动follow链接许可 |
| 唯一facts对象 | 存在性及有界读取元数据；仅packages/venv层类型、environment存在性/类型及符合长度/字符限制的路径值 | 判无committed、有效候选或坏状态。值不自动变成下一读取许可，不输出整份facts或其他键 |
| 选择值对应generation | 本轮仅记录待核身份/pyvenv.cfg/site路径字段，UNKNOWN | 只有下一独立具名范围批准才查存在性、ABI或依赖；不能根据发现值继续沿读 |
| 测试唯一基目录 | 后续单独提出祖先身份、目标初始不存在的元数据 | 决定能否创建，已存在即停；本合同未查询或创建 |
| 运行时凭据/配置 | 仅提出来源解析机制和固定诊断码 | 不读取值或通用环境dump；批准范围内的正常Host解析沿原合同与前置门；新增解析来源/对象另按范围批准 |

本合同不新增上述观察权限，原合同已批准的零模型核验沿原范围及前置门。对未覆盖的新对象或新增范围，后续任务需固定实际路径、字段白名单、编码/长度/总量/时间预算、失败空输出、来源SHA与新单次许可，独审后再请求具体批准。H9–H11已消费许可均不复用，40b5不会自动升级为trusted baseline。

## 6. 执行账本与回收

进入模型前先证明最多3会话、跨会话合计5次实际API。所有网络发起路径先原子预占一次，失败、重试、fallback和辅助调用不退款；下一次将超过5即拒绝。不能只数用户轮次/成功回答，不能靠关retry参数代替逐路径门禁。实际账本保留会话ID、请求序号/用途、固定对象标识、尝试/失败状态和计数，凭据及原始敏感配置不入证据。无法覆盖路径或账本损坏立即停，禁止追加模型/换端点提高额度。

每步失败先保留本次原始双流、固定诊断、时间、源码/包和请求账本。只停止可证明属于本次测试的进程，归属不明不按历史PID/PGID盲杀；记录收尾是否确认，不以外层退出宣称Host全清理。测试目录保留，不自动递归删除；provider撤回只在新Profile、保留原配置备份。REAL_SEND=NO，无渠道、定时消息、生产Gateway重启或产品Soul真源操作。Schema8/虚构来源与既有安全拒绝保持。
