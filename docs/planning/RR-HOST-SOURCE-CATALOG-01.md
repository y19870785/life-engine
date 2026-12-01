# RR-HOST-SOURCE-CATALOG-01 有界元数据清单内核

依据[已审快照设计](RR-HOST-SOURCE-SNAPSHOT-DESIGN.md)M1政策，设计SHA `11968f34ba6da197296f2acbaaf1417c495aecda0e5884b2649189e923e467c7`。当前能力只见[STATUS](../STATUS.md)。本片是该具体政策的本地实现，不是无来源通用包校验器，也不是实际Host清单采集。

## 范围与交付

私有目录固定 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-01`。原A实现标准库 `catalog.py`、合成Fs/测试及可复现演示；原B独立代码审和必要边界探针，root核来源、命令与结果。公开交付 `docs/trials/RR-HOST-SOURCE-CATALOG.md`，说明亲手运行哪些纯合成命令、可观察什么、尚缺什么。不改产品源码/旧工具/已有拒绝测试、Schema或用户文件，不提交或重跑产品全量。

本片仅以受控Fs协议/合成目录树提供metadata；不实现OS/Host适配、不打开真实目录/文件、不调用WSL/Git/Hermes、网络或模型，不创建授权/真实运行入口。根范围仍指设计中的固定Hermes根；协议的身份复核只证明内核按合成返回值执行，不证明真实祖先、用户、设备或实际IO。模块导入及CLI默认不能发现/遍历本机文件；演示只用硬编码无秘密的fixture。

## 行为要求

- 精确实现M1的D排除集、隐藏/敏感后缀排除先于included语法和stat；允许首字符underscore，不strip/正规化放行。所有返回entry含排除项计费；排除不stat/进入、不保留名称到结果或异常。非排除非法名、碰撞、链接/特殊/nlink异常、UID/device不符整体拒绝。
- 有限迭代、排序和DFS：目录/entries/next/depth/rows及总size、IO、FD/iterator租约、检查点deadline遵守设计；先计费后操作，边界不靠无界list/sort/generator耗尽。目录缓冲也有限，不把仅输出有界说成实际解释器硬内存隔离。
- 协议只提供必要metadata/目录操作，无正文read/open或hash接口；未来OS适配仍须独立身份/IO/祖先证明。Fs错误不回显名称/异常正文。类型/计量严格校验（bool不当int），身份变化或关闭失败全部空rows。每个拥有的句柄/iterator唯一关闭；关闭中一项失败仍处理其余，不重试已释放所有权。
- 成功清单只含path/kind/size及固定计量、`SOURCE_SUBSET`、来源完整性`INCOMPLETE`/build `NOT_PROVEN`和合成证据标记，绝不输出HOST_READY/READY。即使零排除也不能证明必需构建资源完整。失败固定码和有限计量、rows=[]，不从异常带回未知输入。
- 单个ASCII JSON+LF名称manifest严格<1MiB；摘要严格<16384B。实现严格解码/验证和编码上限、duplicate keys/nonfinite/字段类型/行数/字段/路径预算，解析前作bytes上限门。编码/解码均纯本地，未集成旧16/32KiB传输，不作跨Host传输证明。输入上限不是通用解析器硬峰值内存保证。

## 验收

先实际运行有意义的失败基线，再实现；保存原始stdout/stderr/exit及源码摘要，测试不能镜像实现排除逻辑推导预期。覆盖正常underscore/嵌套排序、排除无stat、非法名与casefold碰撞、全类型身份拒绝、entries/next/目录/深度/rows/size预算、deadline、变化复核、iterator/open/close失败及剩余清理、错误输出不泄露、超限解析前门、严格codec和导入/CLI无真实Fs行为。无需为测试放宽生产设计caps；需要低cap注入时只能降低且类型/上限有门，不可产生可扩大实际预算的入口。

独立审核针对新代码/测试与具名输入，不复跑历史Host或全产品测试。发现错误保原件，最小修复后复审。完成只代表合成metadata内核可用；未来真实SourceFS适配、逐IO/租约/祖先身份、受限传输、单次默认禁用运行器和新名称披露批准仍须另片闭合，不能跳到Host读取或正文归档。
