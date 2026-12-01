# Hermes 官方loader与MemoryManager零模型试用卡

实际能力与结果见[STATUS](../STATUS.md)，接入目标见[计划](../planning/RR-HERMES-USER-TRIAL-01.md)。本片仅准备受审单次调用。

## 怎样核验

核私有rr-hermes-user-trial-01中的OFFICIAL-LOADER-MANIFEST与完整payload摘要。前置是实际Core初始化完成、既有记录观察fixture_matched及业务前后不变，保留原record UNKNOWN。独审后由主窗口执行一个30秒进程，另2秒收尾观察，每流接纳16384字节，模型0。固定vendorpython以-I-S-B-u执行同目录official-loader-combined-payload.py的/mnt/c绝对路径，stdin EOF。

先按旧固定snapshot核静态文件和旧孤立generation，再仅纠正此新Profile的fixture配置。旧配置必须精确等于36字节旧hash/identity，唯一备份后exclusive staged写入合法memory/provider映射并替换。备份已存在即停。正常load_config须实际读出life_engine；不能把旧SDK直接调用当作YAML解析证据。修正之后无论后续成功与否，都保存新配置hash、身份与备份名，下一步使用新证据，禁止重放旧配置pin。

官方find_provider_dir须精确指向新Profile/plugins/life_engine。配置isolation_mode只读核in_process，不修改其值。调用load_memory_provider且register_skills=False，核SDK源码hash、实际模块路径和插件MemoryProvider类身份。真实MemoryManager完成add、initialize、长句prefetch和shutdown。前后均用同一provider/service读取canonical空查询计数、记录指纹和游标，观察2轮次/1回忆/游标2保持，prompt含第三层和扮演边界。输出只含数量、布尔、字节和摘要。

## 证据边界与停止

允许同一隔离目录内Core运行元数据及这一次fixture配置纠错，不请求新增轮次、汇总、flush或Core probe。只加入sysconfig既有purelib/platlib，不能执行site/.pth、下载或安装。缺依赖只报告固定白名单ModuleNotFoundError名称与新配置回执，保留UNKNOWN。这个工具不能证明整个Hermes运行依赖、CLI自动启动、模型回答或自然度。

本地没有yaml，旧fixture的解析问题属于语法推导，实际解析留给此次load_config。3项本地测试覆盖前置/类身份/prompt断言及普通临时文件备份修正，Windows测试模拟uid且不证明Linux O_NOFOLLOW。旧原流、R3、产品代码和已消费阶段保持。任何失败保留原结果，不重录、删库或重复此调用。
