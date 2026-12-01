# 候选版本对齐试用卡

当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-CANDIDATE-ALIGN-01.md)。

## 本地查验

打开`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-candidate-align-01`的ANALYSIS.md、DELTA.json、SOURCE-BINDING.json、EVIDENCE-VERIFICATION.json及INPUT-BINDING.json，按FINAL-MANIFEST核其摘要。可观察旧97/新108内容文件、11新增文档、8修改、0删除及五份Python行为变化。

在两套原包目录查ARCHIVE-RECEIPT和FINAL-VERIFICATION，对照实际zip SHA。拟候选为`39de97b51568d6fe393b1436f9af42fa3f424a3cfe0dcb1581e5b3866420a753`，manifest为`35c6717c8d6c96c0231eaa7284887f0aeb4e5c85e40d9d99c02be45a4d11fb1d`。原始全量/冒烟终态和流摘要绑定于证据清单，本轮未重跑。

如需重新做静态对齐，可用Python3.12运行私有align_candidates.py。该脚本只在内存核固定两包、不extract、不导入包入口，不连接数据库或Host；输出写入本片私有报告目录。

## 验收边界

能核定候选身份、成员与源码映射、历史验收层级及配置兼容差异。包内FULL_PENDING是打包时的历史标签，外置final提供后续完成回执。现有证据无法证明真实Hermes加载、依赖或模型体验，新候选不继承旧027219包的部署授权。后续具名体验范围须明确绑定所选包和隔离目标。
