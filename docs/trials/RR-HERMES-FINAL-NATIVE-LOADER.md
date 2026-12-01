# 精确Native输入合并后的官方loader试用卡

当前能力与结果见[STATUS](../STATUS.md)。本卡保存该工具的核验方法；执行原件、失败及后续诊断指针见[续接记录](../planning/RR-AUTONOMOUS-HANDOFF.md)。原工具、实际回执与nonce保持。

核私有FINAL-NATIVE-LOADER-MANIFEST。目录白名单沿实际b913原始帧，Native输入沿实际ca44原始帧，两个raw byte SHA均在builder与Guest重复绑定。唯一Native为固定SiteRoot的 `_ruamel_yaml.cpython-314-x86_64-linux-gnu.so`，模块名必须精确 `_ruamel_yaml`。输入metadata为dev2080/ino953713、2721720B、0755、1001:1001、mtime_ns1792949647434024462，SHA为 `cff7e0bd40153df09437092e516ad04be1bde0aa86fe6e96b26ae865b3238578`。

仅在该exact import审计事件内启动一次有界核验窗口，canonical/nofollow、前后path/fd metadata与Root锚相同，≤4MiB请求预算、64KiB块fresh SHA、10秒检查点、成功关闭后才准该次导入。窗口外不准读取此binary，未知Native、ctypes和旧拒绝全部保留。结果分别报告输入已核、import尝试及sys.modules实际模块存在，不能把审计允许写成已加载或整体ABI就绪。

独审后主窗口只启动一个30秒进程，加2秒收尾观察。固定vendorpython -I-S-B-u与final-native-loader-payload.py的/mnt/c绝对路径，stdin EOF，每流16384B接纳。脚本435650B不能塞Windows-c。配置和备份只核，官方loader/MemoryManager/同一service前后2轮次、1回忆与游标2不变，长句prefetch含第三层和扮演边界。允许既定Core元数据写，业务追加/flush/probe/model均0。

本地7项通过，原5项拒绝与目录回归使用原测试文件不改，新2项覆盖exact pin、错hash/metadata/module和合成FD/hash/close窗口生命周期。6B合成内容替身仅证明门控，不证明实际binary读取或加载。builder仅compile/组合，未执行Host。失败输出有界安全module与event/code分类，不输出自由异常/文件内容、不自动重试。Python审计及前后快照不构成OS强隔离或对抗同权限篡改的永久证明。
