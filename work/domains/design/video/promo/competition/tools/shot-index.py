"""创赛镜头表。init 建空表，build 从编排数据生成版本表，find 查时间或原词。"""
import argparse
import json
from decimal import Decimal
from pathlib import Path


def export(folder, data, verify=False):
    fps = Decimal(str(data['帧率']))
    rows = data['镜头']
    if fps <= 0 or not rows:
        raise ValueError('需要正帧率和镜头记录')
    if not data.get("成片") or not data.get("版本"):
        raise ValueError("缺成片名或版本")
    if verify and not (folder / data["成片"]).is_file():
        raise FileNotFoundError(data["成片"])
    end, seen, variants = 0, set(), {}
    for row in rows:
        tag = row['编号']
        if not tag or tag in seen:
            raise ValueError(f'编号缺失或重复 {tag}')
        seen.add(tag)
        a, b = row['起帧'], row['止帧']
        if type(a) is not int or type(b) is not int or a != end or b <= a:
            raise ValueError(f'{tag} 检查主时间线的缺口或重叠')
        end = b
        for key in ('画面', '旁白', '素材', '方式', '片段', '保留与修改', '复查'):
            if not row.get(key):
                raise ValueError(f'{tag} 缺{key}')
        paths = [row['片段']]
        if row['方式'] == 'AE':
            for key in ('工程', '模板', '合成', '图层', '变体'):
                if not row.get(key):
                    raise ValueError(f'{tag} 缺{key}')
            paths.extend([row['工程'],row['模板']])
            pair = row['模板'], row['变体']
            if pair in variants and not row.get('复用理由'):
                raise ValueError(f'{tag} 与 {variants[pair]} 重用模板镜头，核对角度并补依据')
            variants[pair] = tag
        if verify:
            if not isinstance(row.get('核对文件'),list):
                raise ValueError(f'{tag} 需列明核对文件，内置图形可用空数组')
            for value in paths + row['核对文件']:
                if not (folder / value).is_file():
                    raise FileNotFoundError(f'{tag} {value}')
        row['秒'] = f'{a/fps:.3f}–{b/fps:.3f}'
    if end != data['总帧']:
        raise ValueError('末帧与成片总帧不符')
    version = data['版本']
    if not version or any(ch in version for ch in '/\\:*?"<>|'):
        raise ValueError('版本应为文件名的一部分')
    path = folder / ('镜头修改表_' + version)
    md, js = [Path(str(path) + ext) for ext in ('.md', '.json')]
    if js.exists() or md.exists():
        raise FileExistsError('已有快照，请另取版本名')
    lines = [f'# 镜头修改表 · {version}', '', f"{data['成片']} · {fps} fps · {end} 帧。时间含起点，不含终点。按审片版本查找，跨镜转场同时查两侧。", '',
             '| 编号 | 秒 | 画面 | 旁白 | 方式 | 变体 |', '|---|---|---|---|---|---|']
    for row in rows:
        lines.append('| ' + ' | '.join(str(row.get(k,'—')).replace('|','／').replace('\n',' ') for k in ('编号','秒','画面','旁白','方式','变体')) + ' |')
    for row in rows:
        lines.extend(['', f"## {row['编号']}　{row['画面']}　{row['秒']} 秒", ''])
        for key, value in row.items():
            if key not in ('编号','画面','秒','核对文件'):
                lines.append(f'- **{key}**　{value}')
    for key in ('说明','配音'):
        if data.get(key):
            lines.insert(3, data[key]+'\n')
    content = json.dumps(data, ensure_ascii=False, indent=2)
    with js.open('x',encoding='utf8') as f:
        f.write(content)
    with md.open('x',encoding='utf8') as f:
        f.write('\n'.join(lines)+'\n')
    return js


def find(data, query, literal=False):
    import re
    if not literal and re.fullmatch(r'(?:\d+:)?\d+(?:\.\d+)?', query):
        fields = query.split(':')
        sec = Decimal(fields[-1]) + (60 * int(fields[0]) if len(fields)>1 else 0)
        k = sec * Decimal(str(data['帧率']))
        return [r for r in data['镜头'] if r['起帧'] <= k < r['止帧']]
    return [r for r in data['镜头'] if any(query.casefold() in str(r.get(k,'')).casefold()
            for k in ('画面','旁白','屏幕文字'))]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode', choices=['init','build','find'])
    ap.add_argument('path', type=Path, help='init 填项目目录，其他填 JSON 路径')
    ap.add_argument('query', nargs='?')
    ap.add_argument('--text',action='store_true',help='按原词查，纯数字也检索文字')
    ap.add_argument('--check-files', action='store_true')
    args = ap.parse_args()
    path = args.path
    if args.mode == 'init':
        template = path/'镜头编排.json'
        if not template.exists():
            row = dict.fromkeys('编号 画面 旁白 素材 方式 模板 变体 工程 合成 图层 片段 保留与修改 复查'.split(),'')
            row.update(起帧=0, 止帧=0, 屏幕文字='', 核对文件=[])
            with template.open('x', encoding='utf8') as h:
                json.dump(dict(版本='',成片='',帧率=25,总帧=0,镜头=[row]),h,ensure_ascii=False,indent=2)
        print(template)
    else:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        if args.mode == 'build':
            print(export(path.parent, data, args.check_files))
        else:
            if not args.query:
                ap.error('请输入分:秒、秒数或原词')
            print(json.dumps(find(data,args.query,args.text), ensure_ascii=False,indent=2))
