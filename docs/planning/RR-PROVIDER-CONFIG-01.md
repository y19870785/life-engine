# RR-PROVIDER-CONFIG-01：配置失效时禁用，不换目标

后续切片合同。前一生命周期切片完成审核/全量后才实施；当前状态只见[STATUS](../STATUS.md)。
设计与实际反例在私有`rr-next-local-assessment-01/A-PROVIDER-AUDIT.md`及
`PROVIDER-CONFIG-CONTRACT-DRAFT.md`。本合同本身不是执行或验收证据。

## 目标与唯一范围

修复已有坏配置被当作空配置而选择默认目标、非对象配置构造异常，以及is_available/initialize例外外抛。
只改`integrations/hermes_memory/__init__.py`，新增独立包装层测试与试用卡。
不改RecallService、Core、安装器FILES/协议、Schema、已冻结包或旧测试；不访问Host/Home/模型。
普通异常隔离不代表宿主必然会崩溃，也不把替身默认目录选择升级为真实串角色证据。

## 冻结的配置与兼容选择

1. 构造只解析快照，不构造service或访问目标目录。已有settings是完整权威配置：
   runtime_path/root/profile_home三路径缺任一或坏值均禁用，不用环境补齐。
   读取失败、无效UTF-8/JSON、非dict根均禁用；仅真正缺文件允许环境模式。
   dangling link/入口为目录/不可读不算缺文件；只核settings入口，不遍历Home。
2. 无settings时须同时显式给出LIFE_ENGINE_RUNTIME、LIFE_ENGINE_RECALL_ROOT、HERMES_PROFILE_DIR。
   不使用隐式DEFAULT_ROOT或~/.hermes。此项刻意收紧依赖默认目录/部分配置的旧用法，文档明确说明；
   安装器生成的完整配置与三目标环境正例保留。无自动迁移、补写或目标选择恢复。
3. 三路径须精确str，非空/非全空白、无外围空白、NUL或孤立surrogate；内部空格保留。
   不额外要求绝对路径；明确相对/tilde路径仍依赖调用方当前目录与Home，不是完整路径认证。
   解析时不stat/open这些目标，不把验证变成隐式创建或凭据读取。
4. character_name省略默认空串，给出须精确str；auto_record省略默认True，给出须精确bool。
   字符串false、数字0/1、null等不能变成开启记录。未知扩展字段忽略，不作授权依据。
5. service显式注入是可信Python依赖注入：不读settings/env、不构造默认service；
   无配置项能开启该模式，仍执行相同回调失败隔离。注入模式identity_signature返回空dict。

## 生命周期与诊断

- 无效普通配置对象可安全注册为禁用实例。is_available=False，prefetch/system_prompt_block为空串，
  工具列表为空，写/初始化/结束/切换返回None，所有入口均不调用service。
- 有效目标快照固定；is_available与initialize隔离service构造/available普通Exception，
  available只有精确True才可用；其余回调同样检查可用性并隔离普通Exception。
  prefetch只把str渲染结果传出；失败不自动重试、换store、重置游标或重新读取环境。
  不自动重试指单次回调无内部循环；后续Host回调可再次探测相同目标快照。
  成功available=True可清空SERVICE_UNAVAILABLE，配置失效原因不能被回调洗掉。
- auto_record=False仍允许读取，但写轮次及会话汇总入口不得调用remember/flush。
  不改有效True配置原会话边界/接受策略。注入模式不叠加环境写入开关。
- register(ctx)隔离普通Exception并返回None，不重试其他入口；不声称已回滚宿主内部部分注册。
  不吞KeyboardInterrupt/SystemExit，不承诺修复模块import或Host依赖损坏。
- 无效配置及注入实例identity_signature返回{}；有效普通配置保持原life_engine_root形状。
  绑定元数据不是错误诊断；不引入新身份hash协议。
- 增加只读固定诊断方法unavailable_reason()，只返回空串或白名单：
  CONFIG_MISSING_TARGET、CONFIG_READ_FAILED、CONFIG_INVALID、SERVICE_UNAVAILABLE、PROVIDER_REGISTRATION_FAILED。
  不调用service.unavailable_reason、不含异常/路径/JSON/对话，不打印stdout或新增持久错误文件。
  保持recall_status原返回None，诊断不注入模型prompt。

## 实施前验收

新增测试只用临时复制包、合成环境与替身service；Default Home设访问哨兵：

- 完整安装配置与无文件+三环境明确目标正例，目标传递精确、内部空格可用；快照不随环境后改而换目标。
- 坏JSON/UTF8、根list/null/数字、读取异常、缺字段/非法类型/空白/NUL/surrogate、入口目录/断链均禁用；
  同时给诱饵环境目标仍不回退，不构造service/访问诱饵目标。断链若只能用替身证明须如实说明。
- 精确False关闭记忆写入且读取可用，字符串false/0/null拒绝；character_name可省略空串。
- 构造、注册及每个生命周期逐项异常注入、available非bool、render非str，固定安全返回，无敏感诊断。
- 有效注入正例不读配置/env；注入异常同样隔离，无效普通配置不能借该模式自动恢复。
- 三文件FILES复制导入（含非包导入）及真实临时安装配置正例通过，禁止仓库回退/真实Host SDK依赖。
- 真实修前红、必要局部回归、独立复审、源码绑定全量、试用卡，之后才可交付。

不以此修复来源遗忘粒度、参数CLI或Unicode选择；后续串行立片。
