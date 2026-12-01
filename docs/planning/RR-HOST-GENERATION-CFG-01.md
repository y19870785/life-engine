# RR-HOST-GENERATION-CFG-01 候选目录与配置线索观察

依据[STATE实际查验](../trials/RR-HOST-STATE-SELECT-ACTUAL.md)和[环境准入合同](RR-HOST-ADMISSION-02.md)，本片先完成本地工具准备。当前进度见[STATUS](../STATUS.md)。

固定候选目录为 `/home/hechao/.hermes/installs/a02e489949921247/environments/94dee0b1f4f64794b975dd47ea79a26f/venv`，唯一文件为该目录内的 `pyvenv.cfg`。候选来源绑定STATE白名单帧及其最终审核摘要。观察将确认候选目录的nofollow身份和cfg存在性，并提取版本相关线索，供后续解释器与依赖核验使用。

## 读取及计量

仅打开候选目录链的9个固定目录，尝试读取1个regular cfg文件。初次目录打开尝试最多9次，文件请求与返回各8192字节上限，按快照size单次读取。保留SourceFS前后身份保护和全部关闭后发布文件元数据、类型化结果的修复行为。

设计须逐项核固定身份复核计划。初步按冻结SourceFS推导成功路径stat91、fstat110，目录和文件打开/关闭各最多10次、read最多1次。设计审及实施OS替身验证后才采用该上界。身份、权限、链接、预算、短读或关闭异常各按固定reason处理。

完整cfg仅在内存有界读取并计算摘要。输出字段白名单为 `version`、`version_info`、`include-system-site-packages` 的存在性、合规类型和值，以及目录/文件元数据。版本字段值先按ASCII最多128字节设计，布尔字段只接受明确true/false。解析应明确行数、单行、控制字符、重复键、未知键和缺失字段策略，文件其他键值的输出与保存范围为零。

H11行372–402按文件顺序选择第一条可用version或version_info的major/minor作为site-packages路径线索。类型化观察须说明字段顺序和冲突处理，实际ABI、解释器身份与依赖各保留独立证据要求。发现值只作观察结果。原STATE路径声明和本次目录快照分别标明时间及范围。

## 本地实现与交付门

私有根固定 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-generation-cfg-01`，ID为RR-HOST-GENERATION-CFG-01。先设计审，再最小复用STATE修复后的收集/协议/单次许可结构。新schema、固定对象和预算由各自来源摘要绑定，许可默认None，AUTH8/permit9及PREEXEC沿既有门禁。

ASCII帧加LF先定严格小于16384字节，设计须证明字段包络，实施保留序列化长度及parser恰等于cap拒绝。list双流4096，target stdout16384/stderr4096，各12秒观测加2秒收尾。系统Python仅运行冻结读取探针。

必要测试覆盖真实SourceFS加OS替身的精确调用数与故障上界、全close后同buffer发布、cfg精确缺失分类、类型化字段/重复与冲突/编码和白名单、帧门禁、新dispatch与默认禁用/早claim/旧许可拒绝。代码独审通过后冻结具名提案、默认禁用模板和试用卡。仅运行本片本地测试，产品测试记NOT_EXECUTED。

真实新对象读取由后续具体批准覆盖。当前本片只准备工具，STATE单次许可已消费。模型与发送预算0，产品187源、历史原件、Schema8和原体验合同的授权及前置门保持各自绑定。
