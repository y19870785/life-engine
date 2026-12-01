# H5版本观测运行器离线试用卡

当前状态见[STATUS](../STATUS.md)，范围见[H5任务书](../planning/RR-HOST-H5-VERSION-01.md)。

在Windows私有`C:/Users/hechao/.codex/visualizations/2026/10/31/rr-host-h5-version-01`检查DESIGN、独审、冻结清单及测试TERMINAL和原始流；测试命令以实际回执argv为准，不复制Host候选命令运行。

观察离线替身是否证明：终点身份/name/size不符不启动；env固定；新目录已存在拒绝、身份漂移/不空不误删；fd执行不支持拒绝；输出/超时/非零exit明确失败，清理和等待有界；异常不泄漏原文。没跑的项目保持NOT_EXECUTED，设计通过不当代码通过。

本片不运行managed解释器，不创建真实/tmp目录，不访问WSL/Host或模型。FakeFS/mock不证明真实Linux监督器或版本；本地通过后也只是准备工具可审核，不是Hermes运行/依赖/隔离或角色自然度验收。
