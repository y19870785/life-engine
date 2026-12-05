"""离线模型：从文件读取固定回复，供 CLI 与测试使用。

每次 complete 都读文件，便于实验中改提案而不重启进程。
"""
from pathlib import Path


class FileModel:
    name = 'file'

    def __init__(self, path):
        self.path = Path(path)

    def complete(self, messages):
        return self.path.read_text(encoding='utf-8-sig')
