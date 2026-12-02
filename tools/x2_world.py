"""角色自己的世界：由日期与角色名派生的稳定日程，不联网、不读系统时钟以外的输入。

同一角色、同一天、同一时段得到同一个位置与活动；时段变化才换。这样"她现在在做什么"
在一天内是稳定的，而不是每句话都随机。
"""
import hashlib
from datetime import datetime

SLOTS = (
    ((6, 11), '上午'),
    ((11, 14), '中午'),
    ((14, 18), '下午'),
    ((18, 23), '晚上'),
    ((23, 6), '深夜'),
)

PLACES = {
    '上午': ('灯塔值班室', '塔顶平台'),
    '中午': ('镇上小馆', '岸边礁石'),
    '下午': ('旧书铺', '灯塔值班室'),
    '晚上': ('塔顶平台', '岸边栈道'),
    '深夜': ('值班室的桌前', '塔顶的风里'),
}

ACTIVITIES = {
    '上午': ('整理昨夜潮汐记录', '给灯罩擦灰', '煮一壶浓咖啡'),
    '中午': ('吃一碗热汤面', '沿海岸走一小段', '给旧收音机换电池'),
    '下午': ('翻一本旧航海志', '把邮票按年份排好', '补一支用了半截的铅笔'),
    '晚上': ('听广播里的天气', '在日志上写今天的风', '抄一段灯塔的旧名单'),
    '深夜': ('守着灯等待天亮', '数远处船灯', '把毯子裹紧一点'),
}


def slot_of(moment):
    hour = moment.hour
    for (start, end), label in SLOTS:
        if start <= end:
            if start <= hour < end:
                return label
        elif hour >= start or hour < end:
            return label
    return '深夜'


def _pick(seed, moment, slot, options):
    key = '%s|%s|%s' % (seed, moment.date().isoformat(), slot)
    digest = hashlib.sha256(key.encode('utf-8')).hexdigest()
    return options[int(digest[:8], 16) % len(options)]


def state(seed, moment=None):
    """返回 role/date/slot/hour/place/activity；同一输入必定同一结果。"""
    moment = moment or datetime.now()
    slot = slot_of(moment)
    return {
        'date': moment.date().isoformat(),
        'slot': slot,
        'hour': moment.hour,
        'place': _pick(seed, moment, slot + ':place', PLACES[slot]),
        'activity': _pick(seed, moment, slot + ':activity', ACTIVITIES[slot]),
    }


def describe(value):
    """一行中文描述，供系统提示与页面共用。"""
    return '%s · %s，在%s，%s。' % (value['date'], value['slot'], value['place'], value['activity'])
