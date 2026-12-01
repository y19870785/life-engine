# 原闲退异常的单次被动采样

当前能力见[STATUS](../STATUS.md)。本片是既有隔离Hermes启动兼容的V58断点，目标、隔离目标和后续模型计划不变。

V57仅证明受守卫模块导入可完成；V54真实闲退检查中的拒绝仍须取得同次公开异常。只启动原正常Gateway入口，复用原worker/完整hook链、197字节配置、身份/Auth/源与Native守卫；不再启动CLI，复用V53/V54充分输入退出证据。原ready上限120秒，验证本轮owned身份后最多60秒等待一次采样；原32条×4096字节、每worker流64KiB和外层600秒上限不增加。

只在fresh `busy_reason` 源/code/globals、本轮ready runner及其201行except调用原`logging.Logger.debug`时，读取父帧正在捕获的同源TrialRejected。原方法、返回和异常不改，不换trace、不主动调用busy/列表/stop。采样原子claim一次，固定错误代码白名单、最多6个最近公开帧、独立UTF8 2048字节预算，不保对象、参数或自由消息；失败sticky且不重复采。

控制器在owned身份验证后才接纳唯一完整快照，随后仅按原本轮PID/group清理。采到异常且清理完成只记 `UNKNOWN_DIAG_CAPTURED`，不记正常退出、完整runtime验收或联合零模型。无样本、样本失败/来源改变/超限均UNKNOWN。此次模型预算为0，REAL_SEND=NO及所有原安全边界保持；后续仍沿已有授权，在完整前置通过后推进模型测试。

必要合成正反、独审、冻结及fresh最终门完成后，仅root唯一运行 `execute_gateway_idle_v58.py`。用户查验见[试用卡](../trials/RR-HERMES-IDLE-FAILURE-CAPTURE.md)。
