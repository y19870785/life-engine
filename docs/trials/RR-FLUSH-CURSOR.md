# 损坏 flush 游标试用卡

当前开发状态只见 [STATUS](../STATUS.md)，任务依据见[游标切片](../planning/RR-FLUSH-CURSOR-01.md)。

本卡使用临时合成 store，不读取真实 Soul，不接 Hermes、模型或发送渠道。

在仓库根目录运行：

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_flush_cursor.py' -v
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_flush.py' -v
```

可以观察到：首次没有游标文件、新角色没有条目时正常登记；精确整数零有效，
等于完整轮次数时没有新内容且不重写文件。已有文件的坏 JSON、错误根/characters/
当前角色项类型、缺字段，以及负数、bool、字符串、浮点数和越界计数，均应明确拒绝。
服务错误为 `RecallCursorError`，手动工具输出 `ok=false`、`failure_code=CURSOR_INVALID`
并以非零退出，不输出 `NO_PENDING_TURNS` 或正文。损坏游标原始字节、Soul 记录和集合版本保持。
权限等读取失败仍是失败；其他角色条目和扩展字段按原值保留。

兼容范围：现版 state 搭配旧扁平 `{"flushed": ...}` 游标不会自动转换或重放；
已有文件缺 `characters`、当前角色项缺 `flushed` 不再隐式从零开始，非整数不再强制转换。
缺文件与缺当前角色条目仍是合法起点。本切片不修改旧 state 的已有自动迁移路径；
手动 CLI 继续拒绝旧 state 而不迁移。游标写入失败后重试复用既有登记身份的行为仍由第二组测试验证。

不能证明：真实 Host 回合/模型体验、跨进程并发、游标与 Soul 写入原子提交、
迟到轮次排序或历史删除下的计数游标一致性。本卡不引入新布局或迁移。
