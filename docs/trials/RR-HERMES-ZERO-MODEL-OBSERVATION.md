# Hermes 零模型既有记录观察卡

当前能力与实际结果见[STATUS](../STATUS.md)，接入范围见[计划](../planning/RR-HERMES-USER-TRIAL-01.md)。

## 怎样亲手核验

打开私有 `2026/11/09/rr-hermes-user-trial-01`，先核 OBSERVATION-MANIFEST 和冻结脚本摘要，再查看本次观察的原 stdout、stderr 与终态。实际运行由主窗口在独审通过后执行一个20秒进程，另2秒收尾观察，使用既定解释器及固定脚本路径，模型请求0。不要重复 setup、resume 或 record，不手动调用 sync_turn、on_session_end 或 flush。

核对 canonical 空查询的回忆数、实际 RP/Soul 扫描数与游标，目标为2轮次、1条虚构回忆、游标2。核对观察前后相同，`business_unchanged` 为真。分别比较旧拼接查询、原长问句和显式引号锚点的命中数，确认真实官方 provider.prefetch 的长问句和引号查询包含第三层及角色扮演边界。工具只输出数量、布尔及prompt摘要，不输出回忆正文。

## 如何理解结果

旧 `白塔铜钥匙` 查询混合两个位置，词面选择可能为0，不能拿它代替存储总数。新的观察输出 OBSERVED 与独立 `fixture_matched`，原 record 的 UNKNOWN 回执保留。观察不请求新增业务轮次或汇总，但正常 Core 初始化和读取事务仍可更新同一隔离目录中的运行元数据，不能称文件系统只读。

本片验证直接官方SDK钩子的既有记录读取。CLI自动加载、用户模型回答、自然度及渠道发送各需自己的实际证据。命中数或边界不符就保留原结果，不改题、重录或清空游标。
