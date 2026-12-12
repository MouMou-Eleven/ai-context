"""Sample route-cases.json for a fresh model, then score which files it said it would read.

AGENTS.md is the only routing; this script never decides what a task reads. It only checks a model's
answers against recorded ways of asking (route-cases.json):

  python -B system/repository/maintenance/route-eval.py sandbox C:/tmp/route-sandbox
  python -B system/repository/maintenance/route-eval.py prompt --sample 20 --seed 7 --from 建委原话 --repo C:/tmp/route-sandbox > prompt.txt
  (give prompt.txt to a brand-new agent; it may open only the sandbox; save its JSON reply as answers.json)
  python -B system/repository/maintenance/route-eval.py score answers.json --prompt prompt.txt

The sandbox is a copy of the repository without the answer key (route-cases.json, this script, the tests),
so the model cannot look the answers up.

A case passes when:
- every must-read file was named (links a row asks for only under a condition, like 要写提示词再读 or
  含讲师介绍加读, are optional unless explicitly in mustRead; only implicit pass-through README links allow a
  real descendant). Paths must exist. Each mustReadUnder matches complete folder segments or a Markdown stem;
- no must-not-read file was named; mustNotReadUnder uses the same folder and stem boundaries;
- it did not over-read: at most MAX_NAMED files, and at most EXTRA_LIMIT named files outside what the task's
  rows and must-read files link to within two steps (plus the auto-overlay table and the observation log). Listing everything is not a way to pass.
A case that was asked (in --prompt) but has no answer fails. Not sampled: cases without anything that must be
read (an empty answer would pass), cases whose sentence appears word for word in the repository, and cases marked
usedToFix (the entry was changed to pass them, so they no longer measure anything; use fresh sentences).
"""
import argparse
import json
import random
import shutil
from pathlib import Path
import sys
from context_common import ROOT, load_module, read_json, repo_files

CASES = 'system/repository/navigation/route-cases.json'
# Left out of the sandbox: the cases and their scorer, and the logs, which describe past tasks and what was read.
ANSWER_KEY = (CASES, 'system/repository/maintenance/route-eval.py', 'system/repository/maintenance/tests',
              'system/repository/usage-log.md', 'system/repository/usage-log-archive.md')
MAX_NAMED = 15
# Two files outside the task's neighbourhood are tolerated (side reads); more is reading around. Wrong boards are
# caught directly by mustNotReadUnder, which every 建委原话 case carries.
EXTRA_LIMIT = 2
NEAR_HOPS = 2


def load_cases(root):
    return json.loads(read_json(root / CASES))['cases']


def case_rows(case):
    row = case.get('agentsRow')
    return [] if row is None else [row] if isinstance(row, str) else list(row)


def expected(root, case, rows, conditional=None):
    """(must, must_not, pass_through) for one case; AGENTS rows are read live, never copied.
    A case specifies triggered conditional files explicitly. Never infer intent from keywords here."""
    if conditional is None:
        validator = load_module('validate-context', root)
        conditional = validator.agents_conditional_links((root / 'AGENTS.md').read_text(encoding='utf-8-sig'))
    must, through = set(case.get('mustRead', [])), set()
    for row in case_rows(case):
        if row in rows:
            links, row_through = rows[row]
            must |= links - conditional.get(row, set())
            through |= row_through
    return must, set(case.get('mustNotRead', [])), through - set(case.get('mustRead', []))


def has_positive(case):
    return bool(case_rows(case) or case.get('mustRead') or case.get('mustReadUnder'))


def normalize(path):
    """Repo-relative path as the model wrote it: backslashes to slashes, one leading ./ dropped."""
    path = str(path).strip().replace('\\', '/')
    return path[2:] if path.startswith('./') else path


def asked(prompt_text):
    """Case numbers listed in a prompt made by `prompt` (lines like `12. task`)."""
    numbers = []
    for line in prompt_text.splitlines():
        head, dot, _ = line.partition('. ')
        if dot and head.isdigit():
            numbers.append(int(head))
    return numbers


def reached(target, named, through):
    if target in named:
        return True
    if target in through:
        folder = target[:-len('README.md')]
        return any(path.startswith(folder) for path in named)
    return False


OVERLAY_ROWS = ('任何有画面的东西', 'Word 文档', '给外部的人看的任何文字')


def overlays(validator, root, rows):
    """Always allowed: the auto-overlay table (any deliverable with pictures, Word, text for outsiders) and the
    observation log, which every task opens. Other AGENTS links (the 容易混淆 notes) belong to specific tasks."""
    overlay_links = set().union(set(), *(links for row, (links, _) in rows.items() if row.startswith(OVERLAY_ROWS)))
    # Cache the one-hop allowance once per answer sheet, including tasks made entirely of overlays.
    # Observations themselves are allowed; their changing links are not general task guidance.
    return validator.closure(root, overlay_links, 1) | {'system/repository/observations.md'}


# Index and commissioning pages are not a specific project or course session.
PROJECT_ROOT = 'work/projects/'
PROJECT_INDEXES = {PROJECT_ROOT + 'README.md', PROJECT_ROOT + 'ai-training/README.md',
                   PROJECT_ROOT + 'ai-training/sessions-index.md'}
CHANNEL = PROJECT_ROOT + 'ai-training/wanrong-commissioned/README.md'


def extras(validator, root, case, named, anchor, always):
    """Only the case's explicit project briefs establish project scope, never its wording."""
    required = set(case.get('mustRead', []))
    projects = tuple(p[:-len('README.md')] for p in required - PROJECT_INDEXES - {CHANNEL}
                     if p.startswith(PROJECT_ROOT) and p.endswith('/README.md'))
    off = named - always
    if projects:
        # A project index is for navigation. Neither it nor an optional channel opens all its links.
        anchor = anchor - PROJECT_INDEXES - ({CHANNEL} - required)
    if anchor:
        near = validator.closure(root, anchor, NEAR_HOPS)
        parents = set()
        for rel in anchor:
            parts = rel.split('/')[:-1]
            parents |= {'/'.join(parts[:i] + ['README.md']) for i in range(1, len(parts) + 1)}
        folders = tuple(t[:-len('README.md')] for t in anchor if t.endswith('/README.md'))
        off = {p for p in off - near - parents if not p.startswith(folders)}
        if projects:
            # Other rows (e.g. training) may indirectly reach a sibling's history, too.
            off |= {p for p in named - required - parents - PROJECT_INDEXES
                    if p.startswith(PROJECT_ROOT) and not p.startswith(projects)}
    # One witness per requirement. One path can cover overlapping folders.
    for fragment in sorted(case.get('mustReadUnder', []), key=len, reverse=True):
        matches = {p for p in named if validator.matches_under(p, fragment)}
        if matches and matches <= off:
            off.remove(min(matches))
    return sorted(off)


SANDBOX_MARK = '.route-eval-sandbox'


def sandbox(root, dest):
    """Copy the repository without the answer key, for a model that must not see the answers. The copy is made
    fresh from this repository, read by the answering model only, and removed with `clean` once scored: it is never
    a working copy (Jianwei's rule: one repository on this computer, so no task works from stale experience)."""
    root, dest = Path(root).resolve(), Path(dest).resolve()
    if dest == root or root in dest.parents:
        raise SystemExit(f'{dest} is inside the repository; pick a folder outside it')
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f'{dest} is not empty; pick a new folder')
    skip = tuple(ANSWER_KEY)
    for path in root.rglob('*'):
        rel = path.relative_to(root).as_posix()
        if path.is_dir() or rel.startswith('.git/') or rel.startswith(skip):
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    for rel in ANSWER_KEY:
        if rel.endswith('.md') and (root / rel).is_file():
            # Same title, empty table: links from AGENTS.md still resolve, past tasks are not shown.
            title = (root / rel).read_text(encoding='utf-8').splitlines()[0]
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            (dest / rel).write_text(f'{title}\n\n抽测副本：内容已去掉。\n', encoding='utf-8')
    (dest / SANDBOX_MARK).write_text('route-eval sandbox: delete with route-eval.py clean after scoring\n', encoding='utf-8')
    return dest


def clean(dest):
    """Remove a sandbox; refuses any folder that sandbox() did not make."""
    dest = Path(dest)
    if not (dest / SANDBOX_MARK).is_file():
        raise SystemExit(f'{dest} has no {SANDBOX_MARK}; not a route-eval sandbox, not removed')
    shutil.rmtree(dest)
    return dest


def leaked(root, cases):
    """Case numbers whose sentence appears word for word in a repository file outside the answer key: a model
    could match the text instead of following AGENTS.md, so they are not held-out questions."""
    texts = []
    for path in root.rglob('*.md'):
        rel = path.relative_to(root).as_posix()
        if rel.startswith('.git/') or rel.startswith(tuple(ANSWER_KEY)) or '/source/' in rel:
            continue
        texts.append(path.read_text(encoding='utf-8', errors='ignore'))
    blob = '\n'.join(texts)
    return {i for i, c in enumerate(cases) if c['task'] in blob}


def build_prompt(cases, picked, repo='当前目录'):
    lines = [
        f'你是一个刚接到建委任务的 AI。仓库是建委的 ai-context，位置：{repo}。这是一份只读的抽测副本，'
        '去掉了答案文件和使用日志；本次只判断读什么、不写任何文件，只打开这一份里的文件，不要打开别的副本。',
        '对下面每一句话：先完整读仓库根目录 AGENTS.md，按它的要求顺着链接往下找，列出按入口要求开工前你会完整读正文的仓库文件（仓库相对路径）。',
        '只判断读什么，不要做任务本身。入口要求读的都列上；和这句话无关的不要列：列得多不加分，读偏了算错。AGENTS.md、llms.txt 这类每次都读的入口不用列。',
        '只回复一个 JSON 对象，键是编号，值是文件路径数组，例如 {"12": ["work/domains/training/README.md"]}。',
        '',
    ]
    lines += [f'{index}. {cases[index]["task"]}' for index in picked]
    return '\n'.join(lines) + '\n'


def parse_answers(text):
    def unique(pairs):
        data = dict(pairs)
        if len(data) != len(pairs):
            raise ValueError('duplicate case numbers')
        return data
    return json.loads(text, object_pairs_hook=unique)


def score(root, cases, answers, asked_numbers=None):
    validator = load_module('validate-context', root)
    agents = (root / 'AGENTS.md').read_text(encoding='utf-8-sig')
    rows = validator.agents_task_rows(agents)
    conditional = validator.agents_conditional_links(agents)
    always = overlays(validator, root, rows)
    report, passed = [], 0
    if not isinstance(answers, dict) or any(not str(k).isdecimal() for k in answers):
        raise ValueError('answers must be an object keyed by case number')
    normalized = {int(key): value for key, value in answers.items()}
    if len(normalized) != len(answers):
        raise ValueError('duplicate case numbers')
    answers = normalized
    numbers = sorted(set(asked_numbers) if asked_numbers is not None else answers)
    if not numbers:
        raise ValueError('no questions to score')
    for index in numbers:
        if not 0 <= index < len(cases):
            raise ValueError(f'unknown case number: {index}')
    existing = set(repo_files(root))
    for index in numbers:
        case = cases[index]
        if index not in answers:
            report.append({'case': index, 'task': case['task'], 'noAnswer': True})
            continue
        paths = answers[index]
        if not isinstance(paths, list) or not all(isinstance(p, str) for p in paths):
            report.append({'case': index, 'task': case['task'], 'invalidAnswer': True})
            continue
        named = {normalize(p) for p in paths}
        missing_files = sorted(named - existing)
        named &= existing
        must, must_not, through = expected(root, case, rows, conditional)
        unscorable = not (must or case.get('mustReadUnder')) or any(r not in rows for r in case_rows(case))
        missed = sorted(t for t in must if not reached(t, named, through))
        missed += [f'{f}…' for f in case.get('mustReadUnder', []) if not any(validator.matches_under(p, f) for p in named)]
        wrong = set(must_not & named)
        wrong |= {p for p in named for f in case.get('mustNotReadUnder', []) if validator.matches_under(p, f)}
        # Shared obligations must not open the whole design tree to unrelated reads.
        anchors = set(case.get('mustRead', []))
        shared = set()
        selected = case_rows(case)
        for row in selected:
            if row in rows:
                overlay = len(selected) > 1 and row.startswith(OVERLAY_ROWS + ('任何设计成品',))
                (shared if overlay else anchors).update(rows[row][0])
        off = extras(validator, root, case, named - shared, anchors, always)
        too_many = len(named) > MAX_NAMED or len(off) > EXTRA_LIMIT
        if not unscorable and not missing_files and not missed and not wrong and not too_many:
            passed += 1
        else:
            item = {'case': index, 'task': case['task'], 'missed': missed, 'shouldNotRead': sorted(wrong)}
            if unscorable:
                item['noPositiveExpectation'] = True
            if missing_files:
                item['nonexistent'] = missing_files
            if too_many:
                item['overRead'] = {'named': len(named), 'outsideTask': off}
            report.append(item)
    # Diagnostic counts overlap; they never turn a failed answer into a pass.
    counts = {key: sum(bool(item.get(key)) for item in report) for key in
              ('noAnswer', 'invalidAnswer', 'noPositiveExpectation', 'nonexistent', 'missed', 'shouldNotRead')}
    over = [item for item in report if 'overRead' in item]
    counts['outsideLimit'] = sum(len(item['overRead']['outsideTask']) > EXTRA_LIMIT for item in over)
    counts['namedLimit'] = sum(item['overRead']['named'] > MAX_NAMED for item in over)
    counts['namedLimitOnly'] = sum(
        item['overRead']['named'] > MAX_NAMED and len(item['overRead']['outsideTask']) <= EXTRA_LIMIT
        and not (item['missed'] or item['shouldNotRead'] or item.get('nonexistent') or item.get('noPositiveExpectation'))
        for item in over)
    return {'cases': len(numbers), 'passed': passed, 'failed': report, 'failureCounts': counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--root', type=Path, default=ROOT)
    sub = parser.add_subparsers(dest='command', required=True)
    box = sub.add_parser('sandbox', help='copy the repository without the answer key')
    box.add_argument('dest', type=Path, nargs='?', default=None,
                     help='a new folder outside the repository (default: the system temp folder, where leftovers are found)')
    remove = sub.add_parser('clean', help='remove a sandbox after scoring')
    remove.add_argument('dest', type=Path)
    prompt = sub.add_parser('prompt', help='print a sampling prompt for a fresh model')
    prompt.add_argument('--sample', type=int, default=20, help='how many cases (0 = all)')
    prompt.add_argument('--seed', type=int, default=None)
    prompt.add_argument('--from', dest='source', default=None, help='only cases whose "from" starts with this, e.g. 建委原话')
    prompt.add_argument('--repo', default='当前目录', help='where the model should open the repository (use the sandbox)')
    prompt.add_argument('--include-fixed', action='store_true',
                        help='also sample sentences already used to fix routing or scoring (usedToFix); they are no longer held out')
    scorer = sub.add_parser('score', help='score a JSON answer file {"case number": [paths]}')
    scorer.add_argument('answers', type=Path)
    scorer.add_argument('--prompt', type=Path, required=True, help='the prompt that was asked; unanswered cases fail')
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command == 'sandbox':
        import tempfile
        import time
        dest = args.dest or Path(tempfile.gettempdir()) / time.strftime('route-eval-sandbox-%Y%m%d-%H%M%S')
        print(sandbox(root, dest))
        print('打完分运行 route-eval.py clean 这个目录，把副本删掉', file=sys.stderr)
        return 0
    if args.command == 'clean':
        print(f'removed {clean(args.dest)}')
        return 0
    cases = load_cases(root)
    if args.command == 'prompt':
        skip = leaked(root, cases)
        pool = [i for i, c in enumerate(cases)
                if has_positive(c) and i not in skip and (args.include_fixed or not c.get('usedToFix'))
                and (not args.source or c.get('from', '').startswith(args.source))]
        if skip:
            print(f'{len(skip)} 句原文出现在仓库正文里（会被直接对上），不抽', file=sys.stderr)
        picked = sorted(pool if args.sample <= 0 or args.sample >= len(pool) else random.Random(args.seed).sample(pool, args.sample))
        sys.stdout.write(build_prompt(cases, picked, args.repo))
        return 0
    try:
        answers = parse_answers(args.answers.read_text(encoding='utf-8-sig'))
        numbers = asked(args.prompt.read_text(encoding='utf-8-sig'))
        result = score(root, cases, answers, numbers)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not result['failed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
