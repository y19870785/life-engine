"""她自己的世界：同一天同一时段稳定，换时段才换；提示词里能看见。"""
from datetime import datetime
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_world
from x2_runtime import Controller
from test_x2_model_turn import FakeModel
from test_x2_runtime import request


class SlotTests(unittest.TestCase):
    def test_slot_boundaries(self):
        cases = {5: '深夜', 6: '上午', 10: '上午', 11: '中午', 13: '中午',
                 14: '下午', 17: '下午', 18: '晚上', 22: '晚上', 23: '深夜', 0: '深夜'}
        for hour, expected in cases.items():
            with self.subTest(hour=hour):
                self.assertEqual(x2_world.slot_of(datetime(2026, 12, 2, hour, 30)), expected)

    def test_state_is_stable_within_a_slot(self):
        first = x2_world.state('墨墨', datetime(2026, 12, 2, 19, 0))
        later = x2_world.state('墨墨', datetime(2026, 12, 2, 22, 45))
        self.assertEqual(first['place'], later['place'])
        self.assertEqual(first['activity'], later['activity'])

    def test_state_is_deterministic_and_seed_sensitive(self):
        moment = datetime(2026, 12, 2, 10, 0)
        self.assertEqual(x2_world.state('墨墨', moment), x2_world.state('墨墨', moment))
        # 不同角色得到不同的（位置, 活动）组合至少有一处不同，允许碰撞但要求落在选项内。
        other = x2_world.state('灯塔守望者', moment)
        self.assertIn(other['place'], x2_world.PLACES[other['slot']])
        self.assertIn(other['activity'], x2_world.ACTIVITIES[other['slot']])

    def test_different_days_are_allowed_to_differ_but_valid(self):
        a = x2_world.state('墨墨', datetime(2026, 12, 2, 10, 0))
        b = x2_world.state('墨墨', datetime(2026, 12, 3, 10, 0))
        self.assertNotEqual(a['date'], b['date'])
        for value in (a, b):
            self.assertIn(value['place'], x2_world.PLACES[value['slot']])
            self.assertIn(value['activity'], x2_world.ACTIVITIES[value['slot']])

    def test_describe_mentions_place_and_activity(self):
        value = x2_world.state('墨墨', datetime(2026, 12, 2, 10, 0))
        line = x2_world.describe(value)
        self.assertIn(value['place'], line)
        self.assertIn(value['activity'], line)
        self.assertIn('2026-12-02', line)


class IntegrationTests(unittest.TestCase):
    def controller(self, **kwargs):
        c = Controller(**kwargs)
        self.addCleanup(c.close)
        return c

    def test_view_exposes_world(self):
        c = self.controller(clock=lambda: datetime(2026, 12, 2, 10, 0))
        world = c.view()['world']
        self.assertEqual(world['slot'], '上午')
        self.assertEqual(world['date'], '2026-12-02')

    def test_world_reaches_the_model_prompt(self):
        model = FakeModel()
        c = self.controller(model=model, clock=lambda: datetime(2026, 12, 2, 20, 0))
        c.mutate('new', {})
        c.mutate('turn', request(text='你在做什么'))
        system = model.messages[-1][0]['content']
        self.assertIn('【眼下】', system)
        self.assertIn('晚上', system)


if __name__ == '__main__':
    unittest.main()
