"""按一项交付的分类核对拟读清单。只读已有入口和它们标明的关系，不判断自然语言。"""
import argparse
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys

from context_common import ROOT, NAVIGATION, MAINTENANCE, load_module

entry = load_module('validate-context')
evolution = load_module('evolution-status')
STAGES = ('起步', '制作', '交付')
BLOCK = re.compile(r'^<!--选读\n(.*?)^-->$', re.M | re.S)
LINK = re.compile(r'\[([^\]\n]+)\]\(([^)\s#:]+)(?:#[^)\s]*)?\)')
EDGE = {'共用', '依赖', '专属', '制作', '交付', '分段', '可免'}
META = {'行', '带上', '相斥', '选定'}
MARK = re.compile(r'^<!--起读 (制作|交付)(?: (.+?))?-->$', re.M)


def local(path):
    """仓库相对路径，拒绝跨界。"""
    path = path.replace('\\', '/').split('#', 1)[0]
    path = posixpath.normpath(path)
    if path in ('', '.', '..') or path.startswith(('/', '../')) or ':' in path:
        raise ValueError('路径须在仓库内：' + path)
    return path


def by_title(names, title):
    matches = [x for x in names if x.startswith(title)]
    if len(matches) != 1:
        raise ValueError(f'任务行前缀须唯一：{title}（命中 {len(matches)} 行）')
    return matches[0]


def linked(source, body):
    links = {}
    for title, href in LINK.findall(body):
        links.setdefault(title, set()).add(local(posixpath.join(posixpath.dirname(source), href)))
    return links


def manual(source, body, indexes=None):
    """自动生成的候选方法目录不是关系定义。保留全部手写正文和原表位置。"""
    start, end = '<!-- generated-methods:start -->', '<!-- generated-methods:end -->'
    if start not in body and end not in body:
        return body
    if body.count(start) != 1 or body.count(end) != 1 or body.index(start) >= body.index(end):
        raise ValueError(source + ' 自动方法表标记有误')
    first, _, rest = body.partition(start)
    table, _, last = rest.partition(end)
    if indexes is not None and len(table.encode()) > evolution.ROW_BUDGET_BYTES:
        a = first.count('\n') + 1
        b = a + table.count('\n')
        n = len(body.splitlines())
        indexes[source] = dict(table=[a,b], body=[[i,j] for i,j in [(1,a-1),(b+1,n)] if i<=j])
    return first + '\n' + last


def rules(source, body, annotations=None, indexes=None):
    """关系只引用本页已有的链接名。正文里的案例、相关资料和回链不会递归变成必读。"""
    body = manual(source, body, indexes)
    text = body if annotations is None else annotations
    blocks = BLOCK.findall(text)
    if text.count('<!--选读') != len(blocks) or (annotations is not None and len(blocks) != 1):
        raise ValueError(f'{source} 选读块没闭合或格式有误')
    if not blocks:
        return
    links = linked(source, body)
    for block in blocks:
        for line in block.splitlines():
            words = line.split()
            if len(words) < 3 or words[1] not in META | EDGE | {'先读', '查节'}:
                raise ValueError(f'{source} 选读关系有误：{line}')
            fact, kind, *args = [word.replace('_', ' ') for word in words]
            if '*' in args or (fact == '*' and kind != '共用'):
                raise ValueError(f'{source} 星号只用于本页共用的正文')
            if kind == '行' and (source != 'AGENTS.md' or len(args) != 1):
                raise ValueError('行只在 AGENTS.md 登记一个唯一前缀')
            if kind in ('先读', '查节'):
                if len(args) != (1 if kind == '查节' else 2):
                    raise ValueError('查节引用一个二级标题，先读引用同一文件的起止两个二级标题')
                targets = []
                for title in args:
                    found = set(re.findall(r'\['+re.escape(title)+r'\]\(([^)#:\s]+)#([^\s)]+)\)', body))
                    if len(found) != 1 or len(links.get(title, ())) != 1:
                        raise ValueError(f'{source} 先读链接缺少唯一锚点：{title}')
                    targets.append((next(iter(links[title])), next(iter(found))[1]))
                if targets[0][0] != targets[-1][0]:
                    raise ValueError('先读起止链接须指向同一个文件')
                args = [targets[0][0], targets[0][1], targets[-1][1]]
            if kind in EDGE:
                for title in args:
                    if len(links.get(title, ())) != 1:
                        raise ValueError(f'{source} 链接名不存在或指向多处：{title}')
                args = [next(iter(links[t])) for t in args]
            yield fact, kind, args


def sections(body, stage):
    """相邻内容合并成一个连续区间。缺标记时报错，不截断原文。"""
    lines = body.splitlines(keepends=True)
    bounds = [(m.group(1), i, m.group(2) or '') for i, line in enumerate(lines, 1) if (m := MARK.fullmatch(line.strip()))]
    if [x for x, _, _ in bounds] != list(STAGES[1:]) or any(
            i == len(lines) or not lines[i].startswith('## ') for _, i, _ in bounds):
        raise ValueError('分段标记缺失、重复、错序或没贴着二级标题，请先读全文')
    stops = [i - 1 for _, i, _ in bounds] + [len(lines)]
    i = STAGES.index(stage)
    return dict(start=1, through=stops[i], total=len(lines), bytes=len(''.join(lines[:stops[i]]).encode()),
                next=[f'{STAGES[j]} {stops[j-1]+2}–{stops[j]} {bounds[j-1][2]}'.strip()
                      for j in range(i+1, len(STAGES))])


def focus(body, stage, ranges, *, reference=False, deadline='交付'):
    """中途接手只给一个连续范围。交付时恢复全文，不能通过多加标签把内容越切越碎。"""
    lines = body.splitlines(keepends=True)
    heads = [(evolution.heading_anchor(s[3:]), i) for i, s in enumerate(lines, 1) if s.startswith('## ')]
    def index(anchor):
        matches = [i for i, (title, _) in enumerate(heads) if title == anchor]
        if len(matches) != 1:
            raise ValueError('先读二级标题缺失或重名：' + anchor)
        return matches[0]
    start, stop = len(lines), 0
    for first, last in ranges:
        a, b = index(first), index(last)
        if a > b:
            raise ValueError('先读起止顺序颠倒：' + first)
        start = min(start, heads[a][1] if a else 1)
        stop = max(stop, heads[b+1][1]-1 if b+1 < len(heads) else len(lines))
    if stage == '交付' and not reference:
        start, stop = 1, len(lines)
    rest = [f'{deadline}前补 {a}–{b}' for a,b in [(1,start-1),(stop+1,len(lines))] if a<=b]
    return dict(start=start, through=stop, total=len(lines),
                bytes=len(''.join(lines[start-1:stop]).encode()), next=[] if reference else rest, reference=reference)


def path_hint(name, candidates):
    """只在这项交付已经选中的路径中找唯一相同尾段。仅文件名相同不猜。"""
    parts = PurePosixPath(name).parts
    for length in range(len(parts), 1, -1):
        matches = [p for p in candidates if PurePosixPath(p).parts[-length:] == parts[-length:]]
        if matches:
            return matches[0] if len(matches) == 1 else None
    return None


class Graph:
    def __init__(self, root=ROOT, read=None):
        self.root = Path(root)
        self.read = read or (lambda name: (self.root / name).read_text(encoding='utf-8-sig'))
        self.body = self.read('AGENTS.md')
        self.rows = entry.agents_task_rows(self.body)
        # 叠加和组合表有时只说谁主导。只选这些行，不代表已选过交付物所在的行。
        main = re.split(r'^\|\s*(?:这次要交出|组合)\s*\|', self.body, maxsplit=1, flags=re.M)[0]
        self.primary = set(entry.agents_task_rows(main))
        self.conditional = entry.agents_conditional_links(self.body)
        guide = self.read(MAINTENANCE + '/README.md')
        self.edges = list(rules('AGENTS.md', self.body, guide))
        self.labels = {}
        for fact, kind, args in self.edges:
            if kind == '行':
                if fact in self.labels:
                    raise ValueError('任务别名重复：' + fact)
                self.labels[fact] = by_title(self.rows, args[0])

        # 任务表已有别名；其余条件只登记名字，不复制路径和适用规则。
        found = re.findall(r'^<!--可选条件\n(.*?)^-->$', guide, re.M | re.S)
        if len(found) != 1:
            raise ValueError('维护说明须有一处可选条件名单')
        options = [x.replace('_', ' ') for x in found[0].split()]
        self.conditions = set(options)
        if len(options) != len(self.conditions) or self.conditions & (self.labels.keys() | {'*'}):
            raise ValueError('可选条件名称重复或与任务别名重叠')
        self.allowed = self.labels.keys() | self.conditions | {'*'}

    def check_terms(self, source, group):
        for fact, kind, args in group:
            terms = [fact] + (args if kind in ('选定', '带上', '相斥') else [])
            for term in terms:
                if term not in self.allowed:
                    raise ValueError(f'{source} 未定义的分类：{term}，请核对拼写或登记可选条件')

    def catalog(self):
        """仅在维护和 --list 时沿入口检查所有显式关系，日常核对不做全表检查。"""
        pending = {p for links, _ in self.rows.values() for p in links if p.endswith('/README.md')}
        pending.add('AGENTS.md')
        pages, known, refs = {}, set(), []
        while pending:
            path = min(pending)
            pending.remove(path)
            if path in pages:
                continue
            group = self.edges if path == 'AGENTS.md' else list(rules(path, self.read(path)))
            self.check_terms(path, group)
            here = {x for x, _, _ in group}
            pages[path] = sorted(here - self.labels.keys() - {'*'})
            known.update(here)
            common = {p for fact, kind, args in group if fact == '*' for p in args}
            for fact, kind, args in group:
                if kind == '行':
                    continue
                if kind in ('先读', '查节'):
                    focus(self.read(args[0]), STAGES[0], [args[1:]])
                    continue
                if kind in META:
                    refs.extend((path, x) for x in args)
                    continue
                for target in args:
                    if kind == '可免' and target not in common:
                        raise ValueError(f'{path} 只能豁免本页星号共用的文件：{target}')
                    if not (self.root / target).is_file():
                        raise ValueError(f'{path} 选读正文不存在：{target}')
                    if kind == '分段':
                        sections(self.read(target), STAGES[0])
                    if target.endswith('/README.md'):
                        pending.add(target)
        for path, fact in refs:
            if fact not in known:
                raise ValueError(f'{path} 引用了未定义的分类：{fact}')
        if self.conditions - known:
            raise ValueError('可选条件没有定义关系：' + '、'.join(sorted(self.conditions-known)))
        return pages

    def plan(self, facts=(), rows=(), stage='起步', proposed=None, project=None):
        active = {x.replace('_', ' ') for x in facts}
        supplied = active.copy()
        if '*' in active:
            raise ValueError('请提交明确分类')
        if project:
            active.add("项目")
        chosen = {by_title(self.rows, x) for x in rows}
        active.update(k for k, row in self.labels.items() if row in chosen)
        if not active and not chosen:
            raise ValueError('请先判断交付物，用 --list 看可选入口')
        conflicts, questions = set(), set()
        self.check_terms('AGENTS.md', self.edges)
        submitted, selected = active.copy(), chosen.copy()
        states, inspected, cache, indexes = set(), frozenset(), {}, {}
        context, project_paths = [], {}
        if project:
            projects = json.loads(self.read(NAVIGATION + '/projects.json'))['projects']
            matches = [p for p in projects if project == p['id']]
            if len(matches) != 1:
                raise ValueError('请核对在用项目 ID：' + project)
            project_paths[local(matches[0]['entry'])] = {'项目事实 ' + project}
            context = matches[0].get('domainEntries', [])
        def blocked(path, report=True):
            for key, tags in gated.items():
                if path == key or (key.endswith('/README.md') and path.startswith(posixpath.dirname(key)+'/')):
                    if not tags & active:
                        if report:
                            excluded.add(path + '（缺条件 ' + '、'.join(sorted(tags)) + '）')
                        return True
            return False

        # 先闭合分类，再取文档。新入口可能补充关系，只有命中的 README 才展开。
        while True:
            if inspected in states:
                raise ValueError('选读条件互相排除，无法确定稳定入口，请核对原文')
            states.add(inspected)
            active, chosen = submitted.copy(), selected.copy()
            edges = [('AGENTS.md', *edge) for edge in self.edges]
            for path in sorted(inspected):
                edges.extend(cache[path])
            direct = {k: v.copy() for k, v in project_paths.items()}
            gated, excluded = {}, set()
            whole, segment_rows, span_sources = set(project_paths), set(), {}
            due = {}
            later, maybe, cuts, exempt, spans, lookups = {}, {}, set(), set(), {}, {}
            while True:
                count = len(active)
                for _, fact, kind, args in edges:
                    if fact in active and kind == '带上':
                        active.update(args)
                if count == len(active):
                    break
            for source, fact, kind, args in edges:
                if kind == '专属':
                    for path in args:
                        gated.setdefault(path, set()).add(fact)
                if fact not in active:
                    continue
                if kind == '行':
                    chosen.add(self.labels[fact])
                elif kind == '可免':
                    exempt.update((source, p) for p in args)
            for source, fact, kind, args in edges:
                if fact != '*' and fact not in active:
                    continue
                if kind in ('先读', '查节'):
                    table = spans if kind == '先读' else lookups
                    table.setdefault(args[0], []).append(args[1:])
                    if kind == '先读':
                        span_sources.setdefault(args[0], set()).add(f'先读 {fact} ← {source}')
                if kind not in EDGE or kind == '可免':
                    continue
                for path in args:
                    if fact == '*' and (source, path) in exempt:
                        continue
                    if kind == '分段':
                        cuts.add(path)
                        if source == 'AGENTS.md' and fact in self.labels:
                            segment_rows.add((self.labels[fact], path))
                    reason = f'{kind} {fact} ← {source}'
                    dest = later if kind in STAGES and STAGES.index(kind) > STAGES.index(stage) else direct
                    dest.setdefault(path, set()).add(reason)
                    if dest is later:
                        # 现在已查过一节的文件不重复列入后续文件，补齐提示须取最早的全文要求。
                        due[path] = min(due.get(path, '交付'), kind, key=STAGES.index)
                    elif kind != '分段':
                        whole.add(path)
            for row in sorted(chosen):
                for path in self.rows[row][0]:
                    dest = maybe if path in self.conditional.get(row, ()) else direct
                    dest.setdefault(local(path), set()).add(row[:22])
                    if dest is direct and (row, local(path)) not in segment_rows:
                        whole.add(local(path))
            # 先读本身选择一份原文。另有全文依据时，全文优先，不把它切成局部。
            whole.update(cuts & (spans.keys() | lookups.keys()))
            cuts.difference_update(whole)
            for path in list(spans):
                if path in whole:
                    del spans[path]
                else:
                    direct[path] = span_sources[path]
                    spans[path].extend(lookups.pop(path, []))
            # 只有原文明确要求查某一节才缩小范围。其他入口要读全文时不被截断。
            for path in list(lookups):
                if path in direct:
                    del lookups[path]
                elif path in later:
                    # 先查一节、后读整份时保留补齐提示。
                    spans[path] = lookups.pop(path)
                    direct[path] = {'提前查验收节'}
                else:
                    direct[path] = {'查节 ' + '、'.join(sorted({a for a,_ in lookups[path]}))}
            for required in (direct, later, maybe):
                for path in list(required):
                    if blocked(path, required is not maybe):
                        del required[path]
                        cuts.discard(path)
                        lookups.pop(path, None)
                        spans.pop(path, None)
            found = frozenset(p for p in direct if PurePosixPath(p).name == 'README.md')
            if found == inspected:
                break
            inspected = found
            for path in sorted(found - cache.keys()):
                group = list(rules(path, self.read(path), indexes=indexes))
                self.check_terms(path, group)
                cache[path] = [(path, *edge) for edge in group]
        known = {fact for _, fact, _, _ in edges}
        for source, fact, kind, args in edges:
            if fact not in active and fact != '*':
                continue
            if kind == '相斥':
                conflicts.update(' / '.join(sorted((fact, x))) for x in set(args) & active)
            if kind == '选定' and not set(args) & active:
                questions.add(f'{fact} 请确定：' + '、'.join(args))
        if chosen and (not chosen & self.primary or not direct):
            questions.add('请按具体交付物选择任务主表。自动叠加和组合说明只作补充，多项交付分开核对。')
        if not chosen and not questions:
            raise ValueError('缺少任务入口，不能只给条件。请用 --list 查分类')
        if supplied - known:
            raise ValueError('未识别或与所选入口无关：' + '、'.join(sorted(supplied-known)) + '。请按 --list 列出的所属入口复核。')
        if active - known:
            questions.add('所选范围未涵盖依赖：' + '、'.join(sorted(active-known)))
        if '项目' in active and not project:
            questions.add('按项目列表核对当前事实。已登记的项目可用 --project 指定。')
        for path in direct:
            later.pop(path, None)
        for path in set(direct) | set(later):
            maybe.pop(path, None)
        for path in set(direct) | set(later) | set(maybe):
            if not (self.root / path).is_file():
                raise ValueError('原文不存在：' + path)
        missing, extras, deferred, suggestions, via = [], [], [], {}, []
        if proposed is not None:
            paths = {local(x) for x in proposed}
            missing = sorted(set(direct) - paths)
            home = linked('AGENTS.md', self.body)
            global_files = {'AGENTS.md'}
            for title in ('观察记录', '成品自查', '使用日志', '做事与表达偏好'):
                global_files.update(home.get(title, ()))
            for name in sorted(paths - set(direct) - global_files):
                if not (self.root / name).is_file():
                    alt = path_hint(name, direct)
                    if alt:
                        suggestions[name] = alt
                    else:
                        extras.append(name + '（文件不存在）')
                elif name in later:
                    deferred.append(name)
                elif name in maybe:
                    extras.append(name + '（回原行确认触发条件）')
                elif not blocked(name):
                    # 自选目录夹在本单两个已选入口之间，且确实能逐级点通时，保留但不强加。
                    parent = PurePosixPath(name).parent
                    up = (parent.parent / 'README.md').as_posix()
                    children = {p for p in direct if PurePosixPath(p).parent.parent == parent
                                and p.endswith('/README.md')}
                    def points(page, options):
                        links = linked(page, manual(page, self.read(page)))
                        return any(paths & options for paths in links.values())
                    if (name.endswith('/README.md') and up in direct and children and
                            points(up, {name}) and points(name, children)):
                        via.append(name)
                    else:
                        extras.append(name)
        if spans.keys() - direct.keys():
            raise ValueError('先读范围尚未对应当前入口，请核对原文')
        parts = {p: sections(self.read(p), stage) for p in sorted(cuts)}
        parts.update({p: focus(self.read(p), stage, ranges, deadline=due.get(p, '交付'))
                      for p, ranges in spans.items()})
        parts.update({p: focus(self.read(p), stage, ranges, reference=True)
                      for p,ranges in lookups.items()})
        def ordered(d):
            return {k: sorted(d[k]) for k in sorted(d)}
        # 先核前提和多选。任何尚未分清的差异都留在候选，不把两张清单无条件并起来。
        if conflicts or questions:
            action = '先核对交付物和条件'
        elif suggestions or excluded or extras or deferred:
            action = '先核路径、适用范围和时机'
        elif missing:
            action = '按已确认的分类补读'
        else:
            action = '只列计划' if proposed is None else '已登记范围内未见差异'
        hold = bool(conflicts or questions or suggestions or excluded or extras or deferred)
        return dict(stage=stage, facts=sorted(active), rows=sorted(chosen), now=ordered(direct),
                    later=ordered(later), conditional=ordered(maybe), questions=sorted(questions),
                    conflicts=sorted(conflicts), missing=missing, gated=sorted(excluded), early=deferred, via=via,
                    review=extras, related=context, action=action, suggestions=suggestions,
                    additions=[] if hold else missing,
                    sections=parts, indexes={p: indexes[p] for p in sorted(direct.keys() & indexes.keys())})


def display(d, detail=False):
    print(d['stage'], '、'.join(d['facts']), '｜只核拟选，不证明已读。按原入口补课题、项目和待定观察。')
    print(d['action'])
    for name, target in d['suggestions'].items():
        print('原路径不存在，核对后再替换', name, '→', target)
    for key, title in [('conflicts','同一交付冲突'), ('questions','缺判断'),
                       ('gated','专属条件未满足'), ('review','核对理由，不自动删'), ('early','提前'), ('via','可途经的目录，不另外要求读'),
                       ('missing','需补读' if d['additions'] else '待确认的差额，不直接并入'),
                       ('now','按当前分类推算'), ('later','后续'), ('conditional','回原行判条件'), ('related','关联领域备查')]:
        if not d[key] or (key == 'now' and d['missing'] and not detail):
            continue
        print(title)
        for x in d[key]:
            note = ' ｜' + '；'.join(d[key][x]) if detail and isinstance(d[key], dict) else ''
            print(' ', x + note)
    for path, index in d['indexes'].items():
        print(path, '正文行', index['body'], '自动方法表行', index['table'], '按用途核对适用与例外，保留原表。')
    for path, cut in d['sections'].items():
        scope = '按原文只查' if cut.get('reference') else '本阶段'
        print(path, f"{scope} {cut['start']}–{cut['through']} 行", *cut['next'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('facts', nargs='*', help='只传分类，一次一项交付，如 录播 出片 视频代码')
    parser.add_argument('--row', action='append', default=[], help='任务表首格的唯一原文前缀，可重复')
    parser.add_argument('--project', help='projects.json 中的在用项目 ID')
    parser.add_argument('--stage', choices=STAGES, default='起步')
    parser.add_argument('--plan', nargs='*', help='AI 拟读的仓库相对路径，空清单也可比较')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--detail', action='store_true')
    parser.add_argument('--json', action='store_true')
    a = parser.parse_args()
    try:
        graph = Graph()
        if a.list:
            for key, row in graph.labels.items():
                print(key, row)
            for path, names in graph.catalog().items():
                if names:
                    print(path, '｜', '、'.join(names))
            print('培训课件写讲课内容。课件美化走 PPT。网站开发用编程或秒哒。视频代码和代码叠加只用于做画面。')
            print('其余用 --row 原文前缀。先判断用途，再选对应页的条件。不同交付各自核对。')
            return 0
        result = graph.plan(a.facts, a.row, a.stage, a.plan, a.project)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print('未完成核对，请回原入口：' + str(exc), file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        display(result, a.detail)
    return int(any(result[key] for key in ('conflicts','questions','missing','gated','review','early','suggestions')))


if __name__ == '__main__':
    sys.exit(main())
