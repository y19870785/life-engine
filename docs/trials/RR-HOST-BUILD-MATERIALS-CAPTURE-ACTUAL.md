# 构建材料实际采集查验卡

当前能力见[STATUS](../STATUS.md)，本次单次范围见[提案](../planning/RR-HOST-BUILD-MATERIALS-CAPTURE-ACTUAL-PROPOSAL.md)。本卡只检查已保存证据，不重新调用读取器。

## 亲手检查

在私有 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-build-materials-capture-01` 中，查看 `ROOT-CAPTURE-ACTUAL-INVOKER/TERMINAL.json`、`ACTUAL/RUN-001/FRAME-RESULT.json` 和 `ROOT-CAPTURE-ACTUAL-EVIDENCE-BINDING.json`。在该私有根执行 `Get-FileHash ACTUAL/RUN-001/target.stdout.bin`，3414字节，SHA-256应为 `57c84084072455dc7ef39dd79e615a9fc263cd2ffb70d921b9ed3de338a368a1`。26份授权、许可、原流及终态均有来源绑定。

外层、list和target退出码均0，stderr空。帧为MATERIALS_CAPTURED，6目录、3文件、3次read，请求/返回1298840字节，close_failures=0、resources_closed=true。本次许可已消费，不运行受权派生脚本或删标记重放。

## 本次可观察信息

| 文件 | 字节 | Guest观察SHA-256 |
|---|---|---|
| pyproject.toml | 45437 | `68325d6717bd4ebc3a7b015c5150bea4d5600c612259b9b7393e964caa828761` |
| uv.lock | 1219582 | `f1609519f30dac8886b03e60693e36fa75e033fa3e7259c8c8befe8fb6e34460` |
| pm/lock.json | 33821 | `0ede00c6ee83d3cf7a93fe1b569b31c705cd274d83050547511b2d8c2f244e04` |

项目声明name为hermes-agent、version为0.0.0，Python约束为`>=3.11,<3.15`。uv约束为`>=3.11, <3.15`，两份文本仅逗号后空格不同；内核报告LITERAL_DIFFERENT，不能据此认定PEP不兼容。构建后端声明setuptools.build_meta，构建依赖子集为setuptools==83.0.0和未附版本的wheel。

46条运行依赖在本政策下均未提取，entries为空、unsupported/omitted均46。原始条目没有保存，不能猜其格式、认定文件损坏或临场扩词法。uv只观察到version候选1和package_count候选328，不是已验依赖闭包。pm锁仅识别JSON对象根，语义仍NOT_PROVEN。

## 不能由此证明

实际结果仍为MATERIALS_INCOMPLETE、build_ready=false。项目版本0.0.0不能识别完整Hermes源码或commit；三文件的分时快照也不能证明同一不可变源码树。仍缺准确Hermes来源包、Python构建身份、完整依赖与副作用等构建输入，不能据此安装、启动Hermes或调用模型。

受审写入路径与26份本地原件不含声明原文，仅有白名单帧、固定回执和可信探针源码。文件摘要来自Guest同buffer观察，没有独立再次读取原文件。stat/fstat上界属于代码和OS替身证据，不是实际syscall跟踪。传输收尾不证明全局Host清理，HOST_CLEANUP_NOT_PROVEN保留。

本次没有创建新环境、安装/下载、部署新包或执行Hermes/模型/真实发送。后续应冻结完整来源包与构建输入，材料仍缺时一次列明并停止扩大读取，不能把本卡当新权限。
