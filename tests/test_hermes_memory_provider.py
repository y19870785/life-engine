"""Hermes 记忆 provider 的核心服务：写入、汇总、召回与失败隔离。"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))

from recall_service import BOUNDARY, RecallService  # noqa: E402

NOW = datetime(2026, 10, 20, 9, 0, tzinfo=timezone.utc)


class RecallServiceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='lew-hermes-memory-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()
        self.rootdir = self.base / 'recall'
        self.profile = self.base / 'profile'
        self.profile.mkdir()
        self.service = RecallService(
            ROOT / 'runtime', self.rootdir, self.profile, '仙姑',
            clock=lambda: NOW)

    # --- 初始化 -----------------------------------------------------------

    def test_bootstrap_creates_isolated_store(self):
        self.assertTrue(self.service.available())
        self.assertTrue((self.service.root / 'state.json').exists())
        self.assertTrue((self.service.root / 'install').is_dir())
        self.assertEqual(self.service.unavailable_reason(), '')

    def test_second_service_reuses_same_store(self):
        self.service.ensure()
        before = (self.service.root / 'state.json').read_text(encoding='utf-8')
        again = RecallService(ROOT / 'runtime', self.service.root, self.profile, '仙姑',
                              clock=lambda: NOW)
        self.assertTrue(again.available())
        after = (again.root / 'state.json').read_text(encoding='utf-8')
        self.assertEqual(before, after, '重复初始化不应重建实例或丢作用域')

    # --- 写入与汇总 -------------------------------------------------------

    def test_turns_do_not_become_soul_recall_until_flush(self):
        self.service.ensure()
        self.service.remember_turn('user', '明天下午面试，我有点紧张')
        self.service.remember_turn('assistant', '我记着，别太累')
        self.assertEqual(self.service.recall('面试'), [],
                         '轮次本身不应立刻变成 Soul 回忆录')
        receipt = self.service.flush_recall()
        self.assertIsNotNone(receipt)
        records = self.service.recall('面试')
        self.assertEqual(len(records), 1)
        self.assertIn('仙姑', records[0].content)
        self.assertIn(BOUNDARY.strip('（）'), self.service.render(records))

    def test_flush_is_idempotent_without_new_turns(self):
        self.service.ensure()
        self.service.remember_turn('user', '第一轮')
        self.assertIsNotNone(self.service.flush_recall())
        self.assertIsNone(self.service.flush_recall(), '没有新轮次时不应再写回忆录')
        self.assertEqual(len(self.service.recall()), 1)

    def test_second_batch_creates_second_recall(self):
        self.service.ensure()
        self.service.remember_turn('user', '第一轮')
        self.service.flush_recall()
        self.service.remember_turn('user', '第二轮')
        self.service.flush_recall()
        self.assertEqual(len(self.service.recall()), 2)

    def test_action_result_survives_in_long_batch(self):
        """出图/动作结果在 assistant 一侧；长批次里不能被"用户优先"挤掉。"""
        self.service.ensure()
        for i in range(4):
            self.service.remember_turn('user', f'第{i}轮的要求')
            self.service.remember_turn('assistant', f'第{i}轮的回应')
        self.service.remember_turn('assistant', '这次手动出图已经跑通了，图在这里。')
        self.service.flush_recall()
        content = self.service.recall()[0].content
        self.assertIn('图在这里', content, '最近的动作结果必须出现在回忆录里')
        highlights = [line[2:] for line in content.splitlines() if line.startswith('- ')]
        self.assertEqual(highlights, ['第0轮的要求', '第0轮的回应', '第1轮的要求',
                                      '第1轮的回应', '第3轮的要求',
                                      '这次手动出图已经跑通了，图在这里。'])
        self.assertIn('第3轮的要求', highlights)
        self.assertEqual(len(highlights), 6)
        self.assertEqual(len(highlights), len(set(highlights)))

    def test_second_recall_contains_only_the_new_batch(self):
        """游标切片必须按时间重排，不能把旧批次混进新回忆录。"""
        self.service.ensure()
        self.service.remember_turn('user', '第一批：面试')
        self.service.flush_recall()
        self.service.remember_turn('user', '第二批：写稿子')
        self.service.flush_recall()
        recalls = sorted(self.service.recall(), key=lambda r: r.created_at)
        self.assertEqual(len(recalls), 2)
        self.assertIn('写稿子', recalls[1].content)
        self.assertNotIn('面试', recalls[1].content,
                         '第二批回忆录不得包含第一批的内容')
        self.assertEqual(len(recalls[1].content.splitlines()), len(set(recalls[1].content.splitlines())))

    def test_auto_record_off_skips_writes(self):
        service = RecallService(ROOT / 'runtime', self.service.root, self.profile, '仙姑',
                                auto_record=False, clock=lambda: NOW)
        service.ensure()
        service.remember_turn('user', '不该被记录')
        self.assertIsNone(service.flush_recall())

    # --- 失败隔离 ---------------------------------------------------------

    def test_missing_runtime_is_reported_not_raised(self):
        service = RecallService(Path('/nonexistent-runtime'), self.service.root,
                                self.profile, '仙姑', clock=lambda: NOW)
        self.assertFalse(service.available())
        self.assertNotEqual(service.unavailable_reason(), '')

    def test_render_empty_is_empty_string(self):
        self.service.ensure()
        self.assertEqual(self.service.render([]), '')

    # --- 多角色共享同一个 Soul -------------------------------------------
    # 真实环境里每个 Profile 是独立进程，同一进程并存两个 WorldRuntime 会触发
    # 既有 generation fence，所以这里按"顺序生命周期"验证。

    def open_as(self, name, key):
        profile = self.base / key
        profile.mkdir(exist_ok=True)
        return RecallService(ROOT / 'runtime', self.rootdir, profile, name, clock=lambda: NOW)

    def test_second_character_shares_one_soul_world(self):
        first = self.open_as('殷冬雪', 'dongxue')
        first.ensure()
        soul_scope, rp_scope = first._soul_owner.scope, first._rp_owner.scope
        del first

        second = self.open_as('苏瑶', 'suyao')
        second.ensure()
        self.assertEqual(second._soul_owner.scope, soul_scope,
                         '两个角色必须共用同一个 Soul 作用域')
        self.assertNotEqual(second._rp_owner.scope, rp_scope,
                            '每个角色必须有独立的角色扮演世界')
        self.assertEqual(set(second.characters()), {'dongxue', 'suyao'})

    def test_soul_remembers_other_characters_after_switching(self):
        first = self.open_as('殷冬雪', 'dongxue')
        first.ensure()
        first.remember_turn('user', '我明天下午有个面试')
        first.flush_recall()
        del first

        second = self.open_as('苏瑶', 'suyao')
        second.ensure()
        second.remember_turn('user', '今天写稿写到很晚')
        second.flush_recall()

        # 站在第二个角色上，Soul 已经记得另一段扮演
        joined = '\n'.join(r.content for r in second.recall())
        self.assertIn('面试', joined)
        self.assertIn('写稿', joined)
        self.assertIn('苏瑶', joined)
        self.assertIn('殷冬雪', joined)

    def test_flush_cursors_are_per_character(self):
        first = self.open_as('殷冬雪', 'dongxue')
        first.ensure()
        first.remember_turn('user', '角色一的一句话')
        first.flush_recall()
        del first

        second = self.open_as('苏瑶', 'suyao')
        second.ensure()
        second.remember_turn('user', '角色二的一句话')
        second.flush_recall()
        del second

        again = self.open_as('殷冬雪', 'dongxue')
        again.ensure()
        self.assertIsNone(again.flush_recall(), '角色一没有新轮次，不应再写回忆录')
        self.assertEqual(len(again.recall()), 2)

    def test_legacy_flat_state_is_migrated(self):
        self.service.ensure()
        self.service.remember_turn('user', '迁移前的一句话')
        self.service.flush_recall()
        recalls_before = len(self.service.recall())

        # 手工降级成旧的扁平结构
        state_path = self.service.root / 'state.json'
        state = json.loads(state_path.read_text(encoding='utf-8'))
        entry = state['characters']['profile']
        flat = {'principal': state['principal'], 'owner': state['owner'], 'soul': state['soul'],
                'character': '殷冬雪'}
        for key, value in state.items():
            if key.startswith('soul_'):
                flat[key] = value
        for field in ('owner', 'soul', 'world', 'timeline'):
            flat[f'rp_{field}'] = entry[f'rp_{field}']
        state_path.write_text(json.dumps(flat), encoding='utf-8')
        (self.service.root / 'flush.json').unlink()

        migrated = RecallService(ROOT / 'runtime', self.service.root, self.profile, '殷冬雪',
                                 clock=lambda: NOW)
        self.assertTrue(migrated.available())
        self.assertEqual(migrated.characters(), ('profile',))
        self.assertEqual(len(migrated.recall()), recalls_before,
                         '迁移不得丢失已有回忆录')


if __name__ == '__main__':
    unittest.main()
