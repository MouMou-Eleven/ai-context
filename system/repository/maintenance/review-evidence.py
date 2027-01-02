"""只读核对画面证据的版本、取样窗口和指定目标。只报缺口，不签发成片结论。"""
import argparse
from bisect import bisect_left
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('版本、镜头和对象标识须为非空字符串')
    if value != value.strip():
        raise ValueError('版本、镜头和对象标识不能含首尾空白，请核对来源')
    return value


def ms(value):
    if type(value) is not int or value < 0:
        raise ValueError('时间须为非负整数毫秒')
    return value


def rect(values):
    if (not isinstance(values, list) or len(values) != 4 or
            any(type(x) not in (float, int) or not math.isfinite(x) for x in values) or
            values[0] >= values[2] or values[1] >= values[3]):
        raise ValueError('矩形必须是有效的 [左,上,右,下] 坐标')
    return values


def check_boxes(need, sample):
    boxes = sample.get('boxes', {})
    if not isinstance(boxes, dict):
        raise ValueError('boxes 应为对象名到矩形的映射')
    target = need.get('target')
    if target is None:
        return []
    if target not in boxes:
        return ['目标无坐标']
    left, top, right, bottom = rect(boxes[target])
    flags = []
    if 'safe' in need:
        x, y, r, b = need['safe']
        if left < x or top < y or right > r or bottom > b:
            flags.append('目标超出约定范围')
    if 'frame' in need:
        if need['frame'] not in boxes:
            flags.append('标注框无坐标')
        else:
            x, y, r, b = rect(boxes[need['frame']])
            if not (x <= (left+right)/2 <= r and y <= (top+bottom)/2 <= b):
                flags.append('标注框未含指定目标中心')
    if 'avoid' in need:
        if need['avoid'] not in boxes:
            flags.append('避让对象无坐标')
        else:
            x, y, r, b = rect(boxes[need['avoid']])
            if left < r and right > x and top < b and bottom > y:
                flags.append('指定要避开的两个矩形相交')
    return flags


def group(alerts, version=None):
    """按同一组件的同类信号合并，保留逐条回查的原始序号，不吞掉只有一次的异常。"""
    if not isinstance(alerts, list):
        raise ValueError('请提供原始告警数组')
    groups = {}
    for i, item in enumerate(alerts, 1):
        if not isinstance(item, dict):
            raise ValueError('告警记录必须是对象')
        clip, kind = name(item['clip']), name(item['type'])
        comp = name(item.get('comp') or clip)
        ver = name(item['version']) if 'version' in item else version
        g = groups.setdefault((ver, comp, kind), dict(version=ver, component=comp, kind=kind,
                                                     clips=set(), rows=[]))
        g['clips'].add(clip)
        g['rows'].append(i)
    return [dict(g, clips=sorted(g['clips'])) for g in groups.values()]


def audit(doc):
    if not isinstance(doc, dict):
        raise ValueError('请提供核对清单对象')
    version = name(doc['version'])
    needs, samples = doc['needs'], doc['samples']
    if not isinstance(needs, list) or not needs or not isinstance(samples, list):
        raise ValueError('needs 是非空检查窗口列表，samples 是实际取样列表')
    index = defaultdict(list)
    other = set()
    for seq, sample in enumerate(samples):
        if not isinstance(sample, dict):
            raise ValueError('样本必须是对象')
        clip, t = name(sample['clip']), ms(sample['ms'])
        if name(sample['version']) == version:
            index[clip].append((t, seq, sample))
        else:
            other.add((clip, sample['version']))
    for data in index.values():
        data.sort()
    flags, covered, single, insufficient = [], 0, [], []
    for i, need in enumerate(needs, 1):
        if not isinstance(need, dict) or set(need) - {'clip','window','target','frame','safe','avoid'}:
            raise ValueError(f'第 {i} 个窗口字段有误')
        clip = name(need['clip'])
        if not isinstance(need['window'], list) or len(need['window']) != 2:
            raise ValueError('window 须为 [开始毫秒,结束毫秒)')
        start, end = map(ms, need['window'])
        if end <= start:
            raise ValueError('取样窗口不能是空的')
        if {'frame','safe','avoid'} & need.keys() and 'target' not in need:
            raise ValueError(f'第 {i} 个窗口须用 target 指明被核对的对象')
        roles = [name(need[k]) for k in ('target','frame','avoid') if k in need]
        if len(set(roles)) < len(roles):
            raise ValueError('标注框、目标和避让对象必须独立')
        if 'safe' in need:
            rect(need['safe'])
        data = index.get(clip, [])
        a, b = bisect_left(data, (start,)), bisect_left(data, (end,))
        if a == b:
            insufficient.append(i)
            flags.append(dict(clip=clip, need=i, type='窗口缺同版样本', window=[start,end]))
            continue
        covered += 1
        if data[a][0] == data[b-1][0]:
            single.append(i)
            # 毫秒时间轴上，宽度为 1 的窗口只要求该时刻。更宽的窗口只取一刻就不能说明变化。
            if end - start > 1:
                insufficient.append(i)
        for t, seq, sample in data[a:b]:
            for kind in check_boxes(need, sample):
                flags.append(dict(clip=clip, need=i, type=kind, ms=t, sample=seq+1,
                                  target=need['target'], box=sample.get('boxes', {}).get(need['target']),
                                  safe=need.get('safe'), frame=sample.get('boxes', {}).get(need.get('frame')),
                                  avoid=need.get('avoid'), avoidBox=sample.get('boxes', {}).get(need.get('avoid'))))
    return dict(version=version, fullReviewProven=False, windows=len(needs), sampled=covered,
                ignoredOtherVersions=sorted(other),
                singleInstantWindows=single, insufficient=insufficient, flags=flags,
                status='取样证据不足' if insufficient else ('有待核信号' if flags else '所给数据未触发检查'))


def unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('字段或对象重名：' + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--alerts', action='store_true', help='只归并已有告警，不解释为问题已修复')
    parser.add_argument('--json', action='store_true')
    a = parser.parse_args()
    try:
        data = json.loads(a.file.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)
        if a.alerts:
            groups = group(data)
            result = dict(raw=len(data), groups=groups, fullReviewProven=False)
        else:
            result = audit(data)
            groups = group(result['flags'], result['version'])
        result['scope'] = '仅核输入记录，未证明完整复看。未判断画面美感、动作或声音。'
        if a.json:
            print(json.dumps(result, ensure_ascii=False))
        else:
            if not a.alerts:
                print(result['version'], '有同版样本的窗口', result['sampled'], '/', result['windows'],
                      '其中仅一个时刻', len(result['singleInstantWindows']),
                      '忽略的异版镜头和版本组合数', len(result['ignoredOtherVersions']))
                if result['insufficient']:
                    print(result['status'], '缺样或时段只有一刻，窗口序号', result['insufficient'])
            for g in groups:
                print(g['version'] or '版本未标', g['component'], g['kind'], len(g['rows']), '条，涉及', len(g['clips']), '个镜头',
                      '首例', '原记录' + str(g['rows'][0]) if a.alerts else result['flags'][g['rows'][0]-1])
            print('仅查所给数据，未证明完整复看。用 --json 逐项回查。仍需看实际画面、运动和声音。')
        return int(bool(groups or result.get('insufficient')))
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print('无法核对：' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
