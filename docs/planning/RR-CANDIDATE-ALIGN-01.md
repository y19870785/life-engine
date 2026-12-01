# RR-CANDIDATE-ALIGN-01

依据[交付规划](ROLEPLAY-RECALL-DELIVERY-PLAN-2026-11-04.md)，当前能力与门禁见[STATUS](../STATUS.md)。本片只对齐本地交付候选与证据，产出可供下一部署范围绑定的版本建议。

## 输入与范围

旧候选为Windows私有2026/10/23/rr-package-smoke-01/rr-local-candidate.zip，SHA256为`027219ea831bbd74a0206db8ee5dc1615cd9618982b182ac2dbe1179ef2ebb3c`。拟交付候选为同日rr-unicode-package-smoke-01/rr-local-candidate.zip，外置FINAL-VERIFICATION.json记录SHA256为`39de97b51568d6fe393b1436f9af42fa3f424a3cfe0dcb1581e5b3866420a753`。以实际原件和manifest核验为准。

只读这两套Windows包、manifest、打包脚本和已有验收原件，以及仓库对应源码/测试。包内容使用ZipFile在内存核验，先核成员重复、路径安全及声明关系，每成员最多4MiB、解压内容总预算32MiB，拒压缩异常或越界成员。包与已有解压副本均保持原件，程序内容仅静态比较。测试只在发现必须复现的具体新问题时另定最小范围。

私有产物目录为`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-candidate-align-01`。不访问合成或产品数据库，不运行包内入口，不执行Host/模型/安装，不修改产品源码。

## 验收

1. 核两zip与其manifest原字节hash、成员和内容摘要，确定新增/修改/删除文件及源路径映射。实际数量由原件计算。
2. 将变更映射到已实施行为，列明配置兼容、汇总/游标/来源语义和安装参数影响；保留未知或未全面审核范围。
3. 核拟交付包的既有全量和包冒烟终态、日志及源码绑定，核187当前源码与原全量清单。复用证据需声明实际旧执行时间，不重跑充分检查。
4. 给出拟交付候选建议、精确zip和manifest摘要、验证范围与剩余缺证。原027219授权保持其固定对象，建议候选不自动获得真实部署/模型权限。
5. 交付差异JSON、中文分析、输入绑定和试用卡，并由独立审核代理从原件复核。状态仅更新STATUS，续接仅记操作和下一命令。

本片验收仅支持版本选择和本地证据对齐。未提交工作树的文件保持原样，版本描述注明实际来源。原Schema/安全拒绝/W1/M1及REAL_SEND门禁沿项目规则处理。
