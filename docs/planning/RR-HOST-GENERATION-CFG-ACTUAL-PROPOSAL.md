# GENERATION-CFG具名单次只读提案

当前进度见[STATUS](../STATUS.md)，固定范围见[任务书](RR-HOST-GENERATION-CFG-01.md)，候选来源见[STATE实际查验](../trials/RR-HOST-STATE-SELECT-ACTUAL.md)。本提案待工具、来源和默认禁用模板完成独审后提交批准。

## 固定对象与读取范围

唯一候选目录为 `/home/hechao/.hermes/installs/a02e489949921247/environments/94dee0b1f4f64794b975dd47ea79a26f/venv`，唯一文件为其内的 `pyvenv.cfg`。本次核对目录nofollow身份、cfg存在性和类型化版本线索。

目录初次打开尝试最多9次，regular文件尝试最多1次。固定SourceFS身份复核成功路径上界为91次stat、110次fstat，打开与关闭各最多10次、文件read最多1次。探针UID/EUID1001。目录、文件元数据和解析结果在全部关闭成功后发布。

此次请求cfg完整文件最多8192字节的有界内存读取，分别计量请求与返回。保存字段为目录/文件元数据、摘要，以及version、version_info、include-system-site-packages的存在性、合规值、顺序及冲突标志和首有效major/minor线索。文件其他内容的输出和保存范围为零。

解析采用已审LF/CRLF、256行、单行1024字节、版本字段可打印ASCII最多128字节和明确布尔政策。重复键、编码、控制及分隔符异常使用固定分类。字段顺序按H11选址规则解释，版本结果用于站点路径线索。解释器ABI与依赖可用性由各自证据核验。

## 传输与许可

ASCII单行机器帧加LF严格小于16384字节。仅原已运行Ubuntu/hechao，先固定wsl running-list，再单次系统Python `/usr/bin/python3 -I -S -B -` 运行冻结读取探针。list双流各4096，目标stdout16384/stderr4096，各12秒观测加2秒收尾。原始流仅含上述白名单字段与固定诊断，保存在本机私有目录。

收证根固定 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-generation-cfg-01`，ID为RR-HOST-GENERATION-CFG-01。批准后签发新AUTH8/permit9及fresh nonce，受审模板只填写两项许可常量，另经独立PREEXEC。持久调用标记先于授权读取、ACTUAL创建与传输，单次失败消费本次许可。

Hermes、模型及发送预算均为0。本次观察对象和字段限定如上，原体验合同的授权与前置门继续分别绑定。候选目录身份和cfg线索的观察时间会与先前状态记录分别保存。

## 冻结绑定

| 对象 | SHA-256 |
|---|---|
| Guest | `67a74007e759c61382bb654ccb93a3cc3d9e35fd9f3acee00003b94cc6a15f3b` |
| receiver | `8327ad5fd3766c539fa1505f7f96f3d2ed61b69aa9f4a522ebc3c38a1d073453` |
| invoker | `65b8dca5606abbd43882a1ce55da6f34b02a220cf3bd1b05f75df60699639414` |
| task | `50eb39ef3e05e26e9d8edc960a49c13ab597cfbb6379d76bfb002655a3061918` |
| 代码独审CHECK | `528310fa88c75236d2c3921a4cba1d20c170adddd720689cbc507f60471316d6` |
| 默认禁用模板 | `bfe73df3feeab85026b1e5bc113d97fdac2ab1a2dea58226933eb01f5689d3a8` |

默认模板的两个许可常量均为None；此次冻结只用于提交范围审核。批准后重新绑定授权数据并经过PREEXEC，才可执行单次观察。
