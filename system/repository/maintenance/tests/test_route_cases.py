"""AGENTS.md is the only routing; route-cases.json keeps Jianwei's ways of asking and what they must lead to.

Replaced the keyword router on 2026-12-01. These tests make sure the cheap per-commit checks still catch
what the old router tests caught structurally: a new AGENTS row without an example, a renamed row,
a missing file, and an entry chain that no longer reaches a must-read file. Whether a model reads the right
files is sampled with route-eval.py, not asserted here.
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT, load_module

validator = load_module('validate-context')
evaluator = load_module('route-eval')
CASES = 'system/repository/navigation/route-cases.json'


def markdown_copy(root):
    """Copy every Markdown file plus the case file: enough for link reachability.
    Walks the folder instead of asking git: the commit hook runs tests in a staged snapshot that is no repository."""
    listed = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.md')
              if not any(part.startswith('.') or part == 'node_modules' for part in p.relative_to(ROOT).parts)]
    for rel in listed + [CASES]:
        source = ROOT / rel
        if source.is_file():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)


class RouteCases(unittest.TestCase):
    def test_repository_passes(self):
        self.assertEqual(validator.check_route_cases(ROOT), [])

    def test_every_row_is_parsed(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        self.assertGreater(len(rows), 25)
        courseware = next(v for k, v in rows.items() if k.startswith('写培训**课件**'))
        self.assertIn('work/domains/training/knowledge-pack/README.md', courseware[0])
        self.assertIn('work/domains/training/README.md', courseware[1])

    def check(self, edit_agents=None, edit_cases=None, extra_files=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            markdown_copy(root)
            if edit_agents:
                path = root / 'AGENTS.md'
                path.write_text(edit_agents(path.read_text(encoding='utf-8')), encoding='utf-8')
            if edit_cases:
                path = root / CASES
                data = json.loads(path.read_text(encoding='utf-8'))
                edit_cases(data['cases'])
                path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
            for rel in extra_files:
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text('# 孤立文件\n', encoding='utf-8')
            return validator.check_route_cases(root)

    def test_new_agents_row_without_example_is_blocked(self):
        row = '| 写招聘启事 | [宣传写法](work/domains/self-media/marketing-copy/reader-question-led-promotion.md) |\n'
        errors = self.check(edit_agents=lambda t: t.replace('| 公众号 / 图文文章 |', row + '| 公众号 / 图文文章 |', 1))
        self.assertTrue(any('写招聘启事' in e and '没有示例说法' in e for e in errors), errors)

    def test_renamed_row_leaves_stale_example(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '随便一句', 'agentsRow': '已经删掉的一行'}))
        self.assertTrue(any('已经删掉的一行' in e for e in errors), errors)

    def test_missing_file_is_blocked(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '查一个不存在的文件', 'mustRead': ['work/nope.md']}))
        self.assertTrue(any('work/nope.md' in e for e in errors), errors)

    def test_unreachable_must_read_is_blocked(self):
        # A file nothing links to stands for an entry chain that was cut.
        orphan = 'work/domains/orphan-method.md'
        errors = self.check(edit_cases=lambda c: c.append({'task': '用孤立方法做事', 'mustRead': [orphan]}),
                            extra_files=[orphan])
        self.assertTrue(any(orphan in e and '到不了' in e for e in errors), errors)

    def test_case_and_must_not_overlap_is_blocked(self):
        path = 'work/domains/training/README.md'
        errors = self.check(edit_cases=lambda c: c.append({'task': '自相矛盾', 'mustRead': [path], 'mustNotRead': [path]}))
        self.assertTrue(any('both must and must-not' in e for e in errors), errors)


class RouteEval(unittest.TestCase):
    def setUp(self):
        self.cases = evaluator.load_cases(ROOT)

    def index(self, predicate):
        return next(i for i, c in enumerate(self.cases) if predicate(c))

    def test_agents_row_files_are_required_live(self):
        i = self.index(lambda c: c.get('agentsRow', '').startswith('写实操教程'))
        result = evaluator.score(ROOT, self.cases, {str(i): ['work/domains/training/README.md']})
        self.assertEqual(result['passed'], 0)
        self.assertIn('work/domains/training/standards/tutorial-writing.md', result['failed'][0]['missed'])
        full = evaluator.score(ROOT, self.cases, {str(i): ['work/domains/training/standards/tutorial-writing.md']})
        self.assertEqual(full['passed'], 1)

    def test_pass_through_readme_counts_when_folder_file_is_named(self):
        i = self.index(lambda c: c.get('agentsRow', '').startswith('视频：'))
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        must, _, through = evaluator.expected(ROOT, self.cases[i], rows)
        readme = 'work/domains/design/video/README.md'
        self.assertIn(readme, through)
        named = {p for p in must if p != readme} | {'work/domains/design/video/promo/README.md'}
        self.assertEqual(evaluator.score(ROOT, self.cases, {str(i): sorted(named)})['passed'], 1)

    def test_must_not_read_fails_the_case(self):
        i = self.index(lambda c: c.get('mustNotRead') and not c.get('agentsRow'))
        case = self.cases[i]
        answer = list(case.get('mustRead', [])) + [case['mustNotRead'][0]]
        result = evaluator.score(ROOT, self.cases, {str(i): answer})
        self.assertEqual(result['failed'][0]['shouldNotRead'], [case['mustNotRead'][0]])

    def test_prompt_lists_only_sampled_tasks(self):
        picked = [0, 3]
        text = evaluator.build_prompt(self.cases, picked)
        self.assertIn('0. ' + self.cases[0]['task'], text)
        self.assertNotIn('1. ' + self.cases[1]['task'] + '\n', text)

    def test_unanswered_case_fails_when_prompt_is_given(self):
        # A model that silently skips a hard sentence must not score 100%.
        i = self.index(lambda c: c.get('agentsRow', '').startswith('写实操教程'))
        answers = {str(i): ['work/domains/training/standards/tutorial-writing.md']}
        prompt = evaluator.build_prompt(self.cases, [0, i] if i else [i, 1])
        asked = evaluator.asked(prompt)
        self.assertEqual(len(asked), 2)
        result = evaluator.score(ROOT, self.cases, answers, asked)
        self.assertEqual((result['cases'], result['passed']), (2, 1))
        self.assertTrue(result['failed'][0]['noAnswer'])

    def test_paths_are_normalized_without_eating_dots(self):
        self.assertEqual(evaluator.normalize('.\\work\\a.md'), 'work/a.md')
        self.assertEqual(evaluator.normalize('./work/a.md'), 'work/a.md')
        self.assertEqual(evaluator.normalize('.github/x.md'), '.github/x.md')
        i = self.index(lambda c: c.get('agentsRow', '').startswith('写实操教程'))
        answer = ['work\\domains\\training\\standards\\tutorial-writing.md']
        self.assertEqual(evaluator.score(ROOT, self.cases, {str(i): answer})['passed'], 1)

    def test_folder_fragments_are_scored(self):
        cases = [{'task': '只给目录断言', 'mustReadUnder': ['video/common/ai-generation/'],
                  'mustNotReadUnder': ['/premium-course/']}]
        good = ['work/domains/design/video/common/ai-generation/README.md']
        self.assertEqual(evaluator.score(ROOT, cases, {'0': good})['passed'], 1)
        missed = evaluator.score(ROOT, cases, {'0': ['work/domains/design/video/README.md']})
        self.assertEqual(missed['failed'][0]['missed'], ['video/common/ai-generation/…'])
        wrong_path = 'work/domains/design/graphic/ppt/premium-course/README.md'
        wrong = evaluator.score(ROOT, cases, {'0': good + [wrong_path]})
        self.assertEqual(wrong['failed'][0]['shouldNotRead'], [wrong_path])


class RouteCaseShapes(unittest.TestCase):
    """Shape checks for the folder-fragment fields and row-local reachability."""
    check = RouteCases.check

    def test_repository_has_folder_assertions(self):
        cases = evaluator.load_cases(ROOT)
        self.assertTrue(any(c.get('mustNotReadUnder') for c in cases))
        self.assertTrue(any(c.get('mustReadUnder') for c in cases))

    def test_bad_fragment_field_is_blocked(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '片段写错', 'mustReadUnder': 'ai-generation/'}))
        self.assertTrue(any('must be lists of non-empty strings' in e for e in errors), errors)
        errors = self.check(edit_cases=lambda c: c.append({'task': '片段为空', 'mustNotReadUnder': ['  ']}))
        self.assertTrue(any('must be lists of non-empty strings' in e for e in errors), errors)

    def test_fragment_only_case_is_accepted(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '只有目录断言', 'mustNotReadUnder': ['/premium-course/']}))
        self.assertFalse(any('只有目录断言' in e for e in errors), errors)

    def test_row_case_must_reach_from_its_own_row(self):
        # The AI-generation guide is reachable from AGENTS.md overall, but not from the training row.
        far = 'work/domains/design/video/common/ai-generation/seedance/README.md'
        row = next(k for k in validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
                   if k.startswith('写实操教程'))
        errors = self.check(edit_cases=lambda c: c.append({'task': '教程却要读视频提示词', 'agentsRow': row, 'mustRead': [far]}))
        self.assertTrue(any(far in e and '这一行的链接' in e for e in errors), errors)


if __name__ == '__main__':
    unittest.main()
