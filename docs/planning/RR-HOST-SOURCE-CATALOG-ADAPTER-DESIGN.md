# M1清单OS适配与受限传输设计

依据[任务书](RR-HOST-SOURCE-CATALOG-ADAPTER-01.md)及[M1](RR-HOST-SOURCE-SNAPSHOT-DESIGN.md)，当前能力见[STATUS](../STATUS.md)。用户已选保留当前Host修改版，**本片仍仅本地工具准备，无实际名称读取/披露授权**。冻结内核30df15…不改；不引入ctypes/glibc ABI桥，不打印/重建旧hex工具。以下接口先独审，再实现/全OSmock/代码审/试用卡，最后才准备具名实际提案。

## OS适配：固定根、无正文接口

系统Python≥3.12、Linux、UID/EUID均1001、dir_fd的stat/open、scandir(fd)及O_DIRECTORY/O_NOFOLLOW/O_CLOEXEC能力门在目标访问前失败关闭；无安装/解释器切换。正常解释器/标准库加载与目标API计费分开，探针不导入目标源码；启动候选仅固定系统 `/usr/bin/python3 -I -S -B -`。

祖先固定为`/`→`home`→`hechao`→`.hermes`→`hermes-agent`，预期UID依次0/0/1001/1001/1001，全为非链接目录。GID与所有身份字段第一次snapshot后须稳定，不让caller bool替代检查；祖先可有设备边界但每节点路径/FD都守卫。项目根建立target dev，根内UID1001且同dev，regular nlink必须1，类型/链接/硬链接/跨设备拒绝沿M1。初始snapshot不等于历史源可信或永久不变，名字规则仍有敏感披露风险。

适配器实现内核七方法：open_root固定literal根、stat、open_dir、fstat、open_iterator、next_entry、close。元数据含完整kind/dev/ino/mode/size/mtime/ctime/uid/gid/nlink；所有相对路径从已持有parent FD访问，禁止Path.resolve、readlink、listdir、正文open/read/hash。祖先及目录guard递归核父链、nofollow path stat与FD fstat；regular只stat。初开先stat，open后raw FD立即纳独立所有权，再fstat/身份比对和deadline；未注册到内核的失败FD也只close一次。虚拟lease ID单调唯一，OS FD复用不被误当同一lease。kernel虚拟root lease仅为借用视图，其逻辑close不关闭adapter独立拥有的raw root anchor；anchor保留到kernel结束后的最终guard，最后一次close，由adapter独立账本计费，不重用已关闭FD。

`os.scandir(fd)`返回iterator立即登记，next含EOF计费；只取entry.name，不调用DirEntry.stat/is_dir/is_file，避免隐式目标stat。类别排除在included语法与stat前，原始单组件结构门仍先拒逃逸；排序/DFS及所有返回entry计费由冻结内核执行。iterator.close唯一调用，目录close与iterator.close失败都继续其余收尾。构造scandir若抛错、内部资源不可观测，则固定UNKNOWN/不确定，不猜FD或重试；不以“已登记资源都关了”宣称内部或Host全清理。

## 两层账本与有限资源

| 层 | 计费与上限 |
| --- | --- |
| 冻结内核 | 原M1 caps不扩，3D+4rows仅逻辑callback关系，保留原codec/evidence标签。 |
| 目标Python OS API | 所有祖先、guard、正常/失败路径共用账本：stat+fstat合计≤200000，os.open+scandir构造调用合计≤65536，scandir≤1024，next≤5120；每操作前预占、不退款，返回后再检查deadline。根内初开≤1024，另含固定4祖先，二者均计open/guard账本；目录枚举与返回项仍受entries4096/rows2048等原门。 |
| 所有权/内部预留 | 显式FD与iterator分表、取得即登记；同时预算单位≤32，祖先也占位，每活跃iterator先预留2单位而非准确宣称dup数。根内最大深度下显式目录预算≤4+17，iterator预留2，总23≤32。**这是保守预算，不是标准库内部FD硬峰值证明**；scandir内部dup/全进程FD硬峰值仍NOT_PROVEN，仅作为证据限制，不增设必须证明不可观测内部细节才能提出实际范围的门；managed rawFD/iterator租约、保守单位≤32、public close契约及mock须闭合，任何受管资源异常仍硬拒，不伪造精确追踪。 |
| 关闭/时间 | close API尝试各占账，已拥有资源先移交再close且不重试，失败续清其余；关闭数不超过已登记有效资源。30秒全局目标检查点从首次目标API前起，覆盖内核调用前后及全部收尾后发布前；收尾另2秒观察预算，越时标UNKNOWN但不省略剩余唯一关闭，不宣称可中断阻塞syscall。 |

每个API入口（包括scandir、next、iterator.close）须可注入替身并单独断言真实调用和预占；不是libc/内核syscall追踪。guard放大计量可能先达200k，即停止，不保证逻辑最大目录/成员同时可完成。api_counts固定为stat/fstat/open/scandir/next/close_fd/close_iterator/failures/peak_units九字段：stat+fstat≤200000，open+scandir≤65536且scandir≤1024，next≤5120，close_fd≤open、close_iterator≤scandir，failures≤336192、peak_units≤32，均精确非bool整数；不加入原始路径。与逻辑counts分开输出。运行时getuid/euid能力核为固定预目标调用，不冒作目标stat。具体分支/FD失败路径用全OSmock证明，当前无已测数。

内核返回后仍核固定祖先及项目根路径身份，全部adapter资源成功关闭后才发布；close、guard、期限或预算失败清空kernel_report/summary，保固定码和累计计量，不输出未知/排除名及异常正文。guard只给顺序一致性，不能证明原子树或对抗同权限改写。

## 新机器帧、证据层与接收器

新schema `CATALOG_OS_ADAPTER_V1`，固定status/reason、api_counts、resource_status、kernel_report、evidence_layer。kernel_report保留原`SYNTHETIC_PROTOCOL_ONLY`固定协议标签，不修改旧内核；外层固定`ADAPTER_RESULTS_NOT_INDEPENDENTLY_VERIFIED`，解释为适配器返回数据，不是HostReady。只有未来具名单次运行、原始收证与独审回执能另证明其来自真实目标；mock帧不变成实际观察。清单永远SOURCE_SUBSET/INCOMPLETE/build NOT_PROVEN。

内层合法M1包络≤2048×320+4096=659456B；原ASCII路径无需额外转义，外层嵌入对象而非字符串/Base64。新增固定元数据/计量预留4096B，合计≤663552B<1048576B。内层codec原上限不变；外层ASCII JSON+单LF**严格<1MiB**，摘要另严格<16384B，实际序列化/解析前bytes门双守，不将1MiB再加一层未计量包装。任一等于/超过cap固定空结果拒绝。

新专用严格validator核外层精确keys/枚举/int非bool、计量关系、资源失败与空内层耦合，再调用冻结内核codec核内层；duplicate/nonfinite/额外行/尾随bytes拒绝。新receiver目标stdout cap1048576、stderr4096；list仍双4096；沿冻结H7 Transport的单读者/读前剩余额度/达到cap保守停/EOF机制，不改旧base；本片固定list观察12秒+本地收尾2秒，target观察45秒+本地收尾2秒，Guest目标30秒+收尾观察2秒。45−30−2=13秒只为设计启动/传输余量，不是已测保证。两次传输顺序名义观察/收尾预算合计61秒；阻塞调用及本地持久化不宣称绝对wall硬限。任何timeout均UNKNOWN，不能据外层终止证明Guest已终止或清理。输入cap不是硬内存保证；完整传输、exit0、空stderr及严格帧同时满足才保存成功清单；接收端先严格验证再保存有名机器帧；不完整或畸形raw只保长度/退出/时间等有界计量及固定原因，不落原文或可猜摘要，不能冒充有效名称结果或Host全清理。受限原始流只含获准名称类别和机器字段，正文0。

## 默认禁用与下一验收终点

新root `rr-host-source-catalog-adapter-01`、ID `RR-HOST-SOURCE-CATALOG-ADAPTER-01`，固定task/core/adapter/builder/完整Guest/receiver/invoker SHA。AUTH8/permit9复用结构与冻结H7 native/store思想，默认permit与expected hash均None，旧三声明/CFG等scope全部拒。早claim在读AUTH、建ACTUAL或任何传输前，失败仍消费、不删除重试；精确提案与模板待代码/测试/独审后才定稿，本片不创建live许可。

下一只实现这套具体本地适配：RED→GREEN覆盖所有OS入口预占/祖先变化/排除无stat、raw FD与iterator取得后失败、唯一关闭和剩余收尾、EOF/期限/预算、内外包络和严格codec、新cap dispatch及默认禁用/早claim/旧scope；全部OS/NativeAPI/Transport用mock，证据原流/source pin/三artifact纯重构与试用卡齐后交B代码审。标准库内部FD/全进程硬峰值未知保留证据限制，不再作为永久阻断实际提案的额外门；不得引入C桥、proc新读取或扩cap。实际调用仍必须完整工具/代码/边界独审及具体Host专项批准，受管资源/唯一关闭异常仍失败关闭。无目标正文/完整归档、网络、安装、模型或生产操作；原B/027219/39de及W1/M1/Schema/REAL_SEND门保持。
