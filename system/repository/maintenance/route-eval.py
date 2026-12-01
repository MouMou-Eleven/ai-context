"""Sample route-cases.json for a fresh model, then score which files it said it would read.

AGENTS.md is the only routing; this script never decides what a task reads. It only checks a model's
answers against Jianwei's recorded ways of asking (route-cases.json):

  python -B system/repository/maintenance/route-eval.py prompt --sample 20 --seed 7 > prompt.txt
  (give prompt.txt to a brand-new agent that can open this repository; save its JSON reply as answers.json)
  python -B system/repository/maintenance/route-eval.py score answers.json --prompt prompt.txt

A case passes when every must-read file was named (a pass-through README written as `[入口](x/README.md) →`
counts as reached when the model named a file inside that folder), some named path contains each
mustReadUnder fragment, no must-not-read file was named and no named path contains a mustNotReadUnder
fragment. With --prompt, a case that was asked but has no answer counts as failed.
"""
import argparse
import json
import random
from pathlib import Path
import sys
from context_common import ROOT, load_module, read_json

CASES = 'system/repository/navigation/route-cases.json'


def load_cases(root):
    return json.loads(read_json(root / CASES))['cases']


def expected(root, case, rows):
    """(must, must_not, pass_through) for one case; AGENTS rows are read live, never copied."""
    must, through = set(case.get('mustRead', [])), set()
    row = case.get('agentsRow')
    if row in rows:
        links, row_through = rows[row]
        must |= links
        through |= row_through
    return must, set(case.get('mustNotRead', [])), through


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


def build_prompt(cases, picked):
    lines = [
        '你是一个刚接到建委任务的 AI。仓库是建委的 ai-context（当前目录或你能打开的那份）。',
        '对下面每一句话：先完整读仓库根目录 AGENTS.md，按它的要求顺着链接往下找，列出开工前你会完整读正文的仓库文件（仓库相对路径）。',
        '只判断读什么，不要做任务本身。不确定的不要列。AGENTS.md、llms.txt 这类每次都读的入口不用列。',
        '只回复一个 JSON 对象，键是编号，值是文件路径数组，例如 {"12": ["work/domains/training/README.md"]}。',
        '',
    ]
    lines += [f'{index}. {cases[index]["task"]}' for index in picked]
    return '\n'.join(lines) + '\n'


def score(root, cases, answers, asked_numbers=None):
    validator = load_module('validate-context', root)
    rows = validator.agents_task_rows((root / 'AGENTS.md').read_text(encoding='utf-8-sig'))
    report, passed = [], 0
    answers = {int(key): value for key, value in answers.items()}
    for index in answers:
        if not 0 <= index < len(cases):
            raise ValueError(f'unknown case number: {index}')
    numbers = sorted(set(asked_numbers) | set(answers)) if asked_numbers is not None else sorted(answers)
    for index in numbers:
        case = cases[index]
        if index not in answers:
            report.append({'case': index, 'task': case['task'], 'noAnswer': True})
            continue
        named = {normalize(p) for p in answers[index]}
        must, must_not, through = expected(root, case, rows)
        missed = sorted(t for t in must if not reached(t, named, through))
        missed += [f'{f}…' for f in case.get('mustReadUnder', []) if not any(f in p for p in named)]
        wrong = sorted(must_not & named)
        wrong += sorted(p for p in named for f in case.get('mustNotReadUnder', []) if f in p)
        if not missed and not wrong:
            passed += 1
        else:
            report.append({'case': index, 'task': case['task'], 'missed': missed, 'shouldNotRead': sorted(set(wrong))})
    return {'cases': len(numbers), 'passed': passed, 'failed': report}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--root', type=Path, default=ROOT)
    sub = parser.add_subparsers(dest='command', required=True)
    prompt = sub.add_parser('prompt', help='print a sampling prompt for a fresh model')
    prompt.add_argument('--sample', type=int, default=20, help='how many cases (0 = all)')
    prompt.add_argument('--seed', type=int, default=None)
    prompt.add_argument('--from', dest='source', default=None, help='only cases whose "from" starts with this')
    scorer = sub.add_parser('score', help='score a JSON answer file {"case number": [paths]}')
    scorer.add_argument('answers', type=Path)
    scorer.add_argument('--prompt', type=Path, default=None, help='the prompt that was asked; unanswered cases fail')
    args = parser.parse_args()
    root = args.root.resolve()
    cases = load_cases(root)
    if args.command == 'prompt':
        pool = [i for i, c in enumerate(cases) if not args.source or c.get('from', '').startswith(args.source)]
        picked = sorted(pool if args.sample <= 0 or args.sample >= len(pool) else random.Random(args.seed).sample(pool, args.sample))
        sys.stdout.write(build_prompt(cases, picked))
        return 0
    answers = json.loads(args.answers.read_text(encoding='utf-8-sig'))
    numbers = asked(args.prompt.read_text(encoding='utf-8-sig')) if args.prompt else None
    result = score(root, cases, answers, numbers)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not result['failed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
