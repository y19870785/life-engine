# RR-HOST-H7-SOURCE-IDENTITY-01：Windows来源身份与单次生命周期

当前状态见[STATUS](../STATUS.md)。输入为[H5/H6真实提案](RR-HOST-H5-H6-ACTUAL-PROPOSAL.md)的单次失败：受审调用器退出2，UNKNOWN/FORMAT_REJECTED，ACTUAL和内部STARTED未建。代码门顺序支持未触发WSL/目标启动；不是独立系统trace。事后ROOT-LOCAL-FORMAT-DIAGNOSTIC在AUTH上发现lstat/fstat的ctime口径不同，足触同码，原次精确if未记录，不能倒签。

## 本片范围

用户已委托项目范围内自主修复；本片只本地Windows代码、临时合成文件及元数据API验证/替身测试/独审。不重试旧授权入口，不执行WSL/Host/managed/Hermes/模型，不创建真实ACTUAL或Linux HOME；真实新试另有具名范围确认。H6原件（含仍为AUTHORIZED的历史AUTH）不改，AUTHORIZATION-CONSUMED-RECEIPT明确外部尝试已消费。

新私有目录2026/11/01/rr-host-h7-source-identity-01保存修复候选。固定H6 receiver源码030ec921...和Host payload b0935000...，保留其余scope/cap/fdexec/帧解析逻辑。新receiver独立ROOT/TASK/auth-id，旧H6授权不能通过；不能将恢复、修复或没有Popen当成续用许可。

## 身份修复验收

不得删ctime检查或放宽安全assertRaises来通过。设计选取同一平台语义的Windows native元数据，路径nofollow metadata handle与已打开readfd均用相同稳定文件ID/volume、regular/重解析属性、size、创建/写入/ChangeTime，前后及跨handle核验，任何变化失败。纯标准库ctypes；Win32信息class、结构与权限/错误/关闭语义用官方文档核实，不猜枚举或截断句柄。不支持必要能力就拒绝，不静默退化为少字段身份。

访问只读本机授权/冻结payload等具名来源，cap与短读/前后验证/哈希要求保持；不读取Host路径。不将path创建时间和fd ChangeTime盲比，也不能借差异忽略真实ChangeTime变化。metadata handle一次收尾，失败不能发布完整读取；不读未知文件内容或回显原始异常。

## 生命周期修复验收

旧H6外部尝试已消费但内部STARTED未建；新版本必须用持久单次调用标记保护整个获准调用，包括尚未进入ACTUAL的失败。标记先于真实传输，独占创建/fsync，标记或后续任一失败均不得自动重试。默认/导入不启动；缺失/错误授权零启动且不创建ACTUAL。设计明确授权校验、外部调用标记、内部STARTED的先后、保存失败与恢复语义；既存标记只能返回已消费，不能自动清理或重置。允许只读诊断不意味着允许授权重放。

## 门禁与交付

先短设计与独立范围审；PASS后新增实际RED（含本机合成文件Python两ctime不等的真实案例或明确未复现）/最小修复GREEN，所有新增行为测试。安全用例包含ChangeTime/创建/写入/ID/大小/属性漂移、reparse/path替换、cap与短读、Native API错误/handle位宽/close失败、旧授权拒绝、失败前标记消费与重入零启动。旧断言和H0-H6原件完整保留，不改产品187源/Schema/拒绝/用户脚本，不重旧full。

最终来源、Host payload、receiver、测试及原始终态分别冻结；独审做必要边界probe，再root绑定。可用本机临时合成文件做真实Windows metadata兼容验证，不能升级WSL/Host证据，不得为通过而篡改文件时间戳。每片有离线试用卡，未跑保持NOT_EXECUTED。新真实提案只PROPOSED_NOT_GRANTED，六门/W1/M1/发送不升级。
