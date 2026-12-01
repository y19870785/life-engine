# 构建材料三对象单次只读提案

当前能力见[STATUS](../STATUS.md)，范围与本地验证见[任务书](RR-HOST-BUILD-MATERIALS-CAPTURE-01.md)及[试用卡](../trials/RR-HOST-BUILD-MATERIALS-CAPTURE.md)。本提案供新增范围批准，不能作为执行许可。

## 唯一对象与读取预算

固定项目根 `/home/hechao/.hermes/hermes-agent`，仅以下三个具名regular文件。内容只在Guest内存中读取与评估，不保存或传输文件原文，不跟随文件内的路径、include或URL。

| 对象 | 内容读取上限 |
|---|---|
| `pyproject.toml` | 262144字节 |
| `uv.lock` | 2097152字节 |
| `pm/lock.json` | 1048576字节 |

合计3407872字节，分别计量请求和返回。初次目录打开最多6个、目标文件尝试最多3个、FD打开与关闭各最多9次、目标read最多3次。固定目标身份复核调用计划的统一上界为89次stat、106次fstat，全present为76/99；这是冻结代码和OS替身证据，不是整个Python进程的真实syscall跟踪。

全批目录、文件身份/类型/大小门通过后才读。初始目标stat的确切ENOENT可作为缺材料，祖先、权限、链接或身份错误整批停止。关闭每个已取得的FD只尝试一次，所有关闭成功后才交冻结内核计算内容摘要、解码与解析，并发布来源元数据和报告。关闭状态不确定或失败不发布来源或内核结果，不重试、不放宽预算。

## 输出与保存白名单

只保存固定逻辑名、目录/文件身份快照、大小/摘要、计量、固定诊断及下列内核报告。6个目录与最多3个文件的快照是本次分时观察，不证明不可变Hermes源码身份。

- pyproject的合规项目名、版本字面、Python约束、构建后端字面；前16个运行依赖位置和前8个构建依赖位置中的安全name/specifier子集，以及总数、unsupported、omitted、truncated关系。backend-path和dynamic只输出受限存在性/标志，不输出路径或任意条目。
- uv锁仅顶层version、requires-python字面候选和package列表数量，不输出package记录、URL或来源，不宣称实际锁格式已支持。
- pm锁保持opaque，只输出JSON根类型、受限结构计数及输入摘要，不猜其包/版本语义。
- parse/字面关系、缺项和固定证据层级。字面相同或不同均不证明PEP兼容；结论只能为材料不齐或输入拒绝，没有BUILD_READY或安装命令。

任意URL、凭据、未知键值、异常原文及源正文不原样输出。安全字符子集不是通用秘密识别保证。输入有bytes/编码/行/词法门及解析后树预算，但没有解析器峰值内存或硬wall隔离证明。内核输入拒绝可以是完成受限读取后的材料结论，不代表环境损坏或可安装。

## 执行与传输

只使用原已运行Ubuntu/hechao、UID/EUID1001，先固定running-list确认发行版已运行。目标argv固定为 `wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`，运行自编冻结探针，不执行捕获的Hermes源码或构建入口。

系统Python须≥3.12且tomllib可用，能力门在目标SourceFS构造/stat/open/read之前。缺能力固定停止，不安装解析器、不换解释器。Python及标准库的正常启动/加载与三个具名项目文件的采集计量分别理解，不以目标调用计划声称整个解释器零额外系统IO。

内层ASCII帧加LF严格小于16384字节，以对象嵌套于外层ASCII单行加LF，外层严格小于32768。list双流各4096，目标stdout32768/stderr4096；两段各12秒观察加2秒收尾。Windows只保存白名单帧、固定回执、原始受控双流和可信探针源码。传输进程收尾不升级为全局Host清理证明。

Hermes、模型、发送、安装与下载预算均为0，不改Profile、Soul数据、依赖树、owner状态、定时任务或生产Gateway。原三会话五次API体验授权、027219目标前置门和39de另行部署边界分别保留。

## 单次许可与冻结来源

证据根固定 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-build-materials-capture-01`，ID为RR-HOST-BUILD-MATERIALS-CAPTURE-01。批准后才签发新AUTH8/permit9/fresh nonce，模板仅填写两个许可常量，再经独立PREEXEC。调用标记先于内层授权读取、ACTUAL创建和传输；至多一次，失败同样消费许可。旧STATE/CFG许可不能复用，默认模板保持None。

| 对象 | SHA-256 |
|---|---|
| Guest | `7b26f1395c695095587dfda8c1aca74e59859aa55e7939b216a4452050b4e629` |
| receiver | `901ae56188453a4c0de3e5cd0ede8b29e5f367f504b1d8dc277936d98b89c2e5` |
| invoker | `1bd2bf2c64060bf80e77c7ea9b9822b1c6866699e69120e34b93f4fe11374404` |
| task | `7c89f5fb7431b4b43c09c3375dcc2c15ddfab94a5b1e2bf8c4e915c1521bdf6e` |
| R2代码独审CHECK | `24a71e40de288947abef85e38707b4ab0371ce55ed41a94b6341ca77dccc279c` |
| 默认禁用模板 | `f4c1922c0d01fd087f28edbdd8ebbdfe9440b191d8543c3e4e0b3669d795944e` |

本提案不选择Hermes/Python发行来源或Provider包，不批准后续安装、联网、导入Hermes或模型调用。实际材料若仍不足，保存具体缺项并停止，不继续逐文件扩读。
