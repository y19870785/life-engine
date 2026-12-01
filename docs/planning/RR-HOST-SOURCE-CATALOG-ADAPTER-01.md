# RR-HOST-SOURCE-CATALOG-ADAPTER-01 受限清单工具适配准备

依据[已审M1政策](RR-HOST-SOURCE-SNAPSHOT-DESIGN.md)、[合成内核任务](RR-HOST-SOURCE-CATALOG-01.md)及用户选择保留当前Host修改版的本地准备方向。当前能力只见[STATUS](../STATUS.md)。内核SHA `30df15ebe02953ec62b39c6b444b6bce41a32af93cee1fc6fedd7ba9b9189081`、R2 manifest `e6a9cb74d77465cb95e793824d645758a4b3a1f150d1f6e7517911084ff2d3a8`，均作为不改的输入。

## 本片范围与顺序

只准备固定 `/home/hechao/.hermes/hermes-agent` 元数据名称清单的完整工具，不执行Host/WSL/网络/Git/Hermes或模型，不读目标正文，不创建实际许可。私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-adapter-01`。原A先产精简设计/输入绑定（公开 `RR-HOST-SOURCE-CATALOG-ADAPTER-DESIGN.md`），同B独审设计后再实现、实际mock失败基线/通过、独立代码和边界审、试用卡及默认禁用提案模板。设计未闭合不直接写宽泛执行工具；不再询问已确定的B/源码准备方向。

复用既有受审可信读取/传输工具的思想或冻结字节均可，但须核精确接口/限制，旧SourceFS/接收器和审件不修改。不得把旧32KiB接收器宣称已支持1MiB metadata，或把纯合成内核的evidence标签改成Host就绪。输出应明确区分内核历史验证层、适配器返回数据和未来实际运行证据；如需新封装，具名新schema，保legacy不变，不能出现尚未运行就声称真实观测的当前状态。

## 设计与实现必须封闭

1. **OS适配**：固定系统Python可信探针，运行时/UID/EUID/dir_fd/nofollow等能力门在目标访问前失败关闭。祖先链逐节点预期身份政策须明确，目标根及根内UID1001、同设备、nofollow/路径-FD守卫、nlink/类型拒绝遵M1。目录与iterator所有权包括隐藏dup/失败未注册对象；有效资源先纳所有权再可失败，不因deadline省略清理。无正文read/open/hash接口，不导入/执行目标源码。正常解释器/标准库加载与目标访问分开说明。
2. **目标OS接口计量**：每个os.stat/fstat/open/scandir/next/close等入口先计费，覆盖祖先/守卫/枚举/迭代器租约和内部资源保守预留/失败路径，不用内核3D+4rows代替目标OS接口计量。M1既有上限不自动扩大；若全部控制流无法在cap内证明，就固定失败而非绕过。列可证明的调用/FD上界及其仅mock/静态证据层，checkpoint deadline不宣称可硬中断syscall。清理优先唯一关闭并续清其余，超时/失败输出不泄露名字。
3. **输出与传输**：仅M1准许的path/kind/size及固定计量/缺项，排除名/未知名/异常文本/目标正文不输出。名称manifest严格<1MiB、摘要<16384B；任何新外层封装的字节上界须独立推导并冻结，流收取/内存/单帧/EOF/超时/stderr及失败清空也有界。对大于旧帧的输出应有新编码/接收器，不先Base64再无界parse。一般ASCII类别与排除不是secret识别保证，真实请求必须明示规则覆盖的未知名称披露风险。
4. **默认禁用与单次**：新task/root/工具SHA绑定，原AUTH8/permit9思路、新授权ID/早claim覆盖ACTUAL前失败，禁止重用已消费三声明/CFG许可。生产运行入口默认None拒绝，拒绝发生在任何WSL/Host调用前；mock不得意外进入真实subprocess。具名提案仅在代码/测试/独审后定稿，未获用户该新范围批准不签发/运行实际许可。不得重建自动续跑或真实发送/定时任务。
5. **完整性边界**：清单至多SOURCE_SUBSET、来源INCOMPLETE/build NOT_PROVEN，不能凭metadata断言源码一致/完整、commit、ABI、可安装、隔离或体验。正文仍须精确成员与独立原文保存范围，原027219条件权限、39de另批、唯一B目录与W1/M1/Schema/REAL_SEND门保持。

## 验收与交付

先冻结具体设计与cap/协议、经同B审再实现。OS全入口用mock覆盖正常嵌套、排除不stat/进入、链接/替换/硬链接/跨设备/祖先变化、资源取得后的失败与close不确定、枚举项与EOF预算、每个目标OS API入口计量、各deadline、超长/畸形/重复键/非finite/前置长度门、stderr/超时/早EOF/尾随数据、默认禁用与单次消费。保实际RED、原流/exit、源码前后绑定；不弱化断言，不跑旧产品full。

试用卡 `docs/trials/RR-HOST-SOURCE-CATALOG-ADAPTER.md` 给纯mock复验命令、可观察结果及不能证明的真实边界。root只在静态/代码/边界独审和精确提案都闭合后申请这一次新增只读范围；本任务书不是读取/名称披露/正文复制/网络/安装许可。STATUS和续接仅root改，其他文件链接单一状态源，不复制当前状态块。

## 计量口径澄清

这里的OS计量指Python目标OS API入口（包括所有祖先/guard/枚举/关闭路径），与内核逻辑callback计数分开。使用标准库scandir(fd)及iterator唯一关闭，内部资源作保守预留；不将libc/内核内部调用或隐藏FD数量写成已精确追踪/已测硬峰值。不为追求该口径引入ctypes/glibc ABI桥。若所需标准库内部上界没有证据，明确保留限制与实际执行门，而非伪造证明或扩cap。
