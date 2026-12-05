"""CEE 端口：宿主只需实现这两样，CEE 不直接调模型或读系统时钟。"""
from typing import Protocol


class ModelPort(Protocol):
    def complete(self, messages):
        """返回模型文本；失败由宿主抛异常，CEE 不重试。"""
        ...


class ClockPort(Protocol):
    def now(self):
        """返回 ISO8601 字符串。"""
        ...
