"""文档状态一致性：当前状态词只能出现在 STATUS，或带历史横幅的文档里。

铁律 7 说「当前状态只写在 docs/STATUS.md，其他文档用链接」。这条测试把规则变成
可执行的检查：任何文档只要出现 `ACTIVE_MAINLINE` / `ACTIVE_STAGE`，开头就必须
带一个历史横幅（同时含 STATUS 链接与"历史/快照"字样），否则就是又一份状态源。
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
STATUS_WORDS = ('ACTIVE_MAINLINE', 'ACTIVE_STAGE')
BANNER_LINES = 12
HISTORY_MARKERS = ('历史', '快照', 'HISTORICAL', '过时')


def entry_docs():
    """根目录入口文档与 docs 顶层文档；历史子目录不在范围内。"""
    return sorted(list(ROOT.glob('*.md')) + list((ROOT / 'docs').glob('*.md')))


class DocStatusSourceTests(unittest.TestCase):
    def test_status_words_require_history_banner(self):
        offenders = []
        for path in entry_docs():
            if path.name == 'STATUS.md':
                continue
            text = path.read_text(encoding='utf-8')
            if not any(word in text for word in STATUS_WORDS):
                continue
            head = '\n'.join(text.splitlines()[:BANNER_LINES])
            linked = 'STATUS.md' in head
            marked = any(marker in head for marker in HISTORY_MARKERS)
            if not (linked and marked):
                offenders.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(offenders, [],
                         '这些文档含当前状态词，却缺少「指向 STATUS + 标为历史」的横幅：%s' % offenders)

    def test_status_document_itself_exists(self):
        self.assertTrue((ROOT / 'docs' / 'STATUS.md').is_file())


if __name__ == '__main__':
    unittest.main()
