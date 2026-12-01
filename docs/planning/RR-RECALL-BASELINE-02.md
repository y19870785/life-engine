# RR-RECALL-BASELINE-02

依据[交付规划](ROLEPLAY-RECALL-DELIVERY-PLAN-2026-11-04.md)，当前进度见[STATUS](../STATUS.md)。本片建立新的预冻结独立召回基线，供后续策略改进选择反例。

## 数据与冻结

在私有`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-recall-baseline-02`创建版本化合成案例。8批新故事、标签b01至b08，标签不出现在查询中；14条查询分3明确命中、3同义、4负例、2多批消歧/竞争、2中英或Unicode。独立于旧v1叙事和问句，预先声明开发8/保留6的类别分层分组。

保留组属于流程分组，数据与结果在团队共享空间可见。本片称预冻结独立基线，严格盲测需要另一个独立数据合同。

案例JSON原bytes≤32768，固定time_origin，每批1至3轮，角色仅user/assistant，每轮UTF8≤512，每条查询UTF8≤512。沿现有retrieval的character/batches/queries结构，保留id/query/desired/reason并增加category/partition。desired仅引用已声明批次标签，禁止重复ID、未知标签及空理由。标注依据为故事语义，当前召回输出不作为修改期望依据。

先写案例与标注理由，只用静态检查核格式和界限，由B独立审歧义、类别、分组及与v1重叠。正式PASS后冻结原bytes SHA、任务与源清单，再编写/运行基线工具。歧义在运行后出现时登记新版本议题，保留本版原观察。

## 基线方法

复用tools/roleplay_recall_eval.py的SyntheticRun.retrieval，直接传入新corpus，每次创建新的TemporaryDirectory。旧v1内容、CORPUS常量、hash、评测入口及原安全断言保持原件。新私有runner只允许固定合成corpus，没有真实数据根或任意入口参数。程序与案例只作固定代码与数据加载。

输出逐案desired/actual、missing/off_topic、返回数量和prompt字节，保存category/partition，分类汇总正例缺失与负例误注入。MET/GAP沿原语义，执行成功与质量达标分开。保留两次独立临时环境运行的原流、终态及源码/案例摘要，比较标签与指标语义一致性；随机内部ID不作为质量指标。

本片只运行retrieval阶段出现的FICTIONAL来源及render检查，标明其他旧安全phase为NOT_EXECUTED_THIS_SLICE。受测源绑定到当前187份原件和服务/评测入口，原测试与包验收按其历史范围引用。

## 验收与交付

实现范围为私有案例、runner及必要测试/报告，公开只新增任务、试用卡及状态入口。新增runner的hash/大小拒绝、未批准案例零临时库构造、GAP如实报告与输出绑定等行为需对应测试。实际基线不调用Hermes、模型、Host、安装包入口、产品数据库或第三方依赖。

每轮基线真实创建并清理自己的合成临时库，禁止执行案例文本。保留冻结前独审、代码审、必要测试、两次基线终态和差异报告。试用卡说明如何复验、可观察到什么及未覆盖范围。产品187源、原v1和用户文件保持，独审完成后向用户汇报指标及最小可改进问题，再立下一策略切片。此任务本身不调整召回策略或部署版本。
