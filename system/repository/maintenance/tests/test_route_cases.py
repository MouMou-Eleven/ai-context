"""AGENTS.md is the only routing; route-cases.json keeps Jianwei's ways of asking and what they must lead to.

Replaced the keyword router on 2026-12-01. These tests make sure the cheap per-commit checks still catch
what the old router tests caught structurally: a new AGENTS row without an example, a renamed row,
a missing file, and an entry chain that no longer reaches a must-read file. Whether a model reads the right
files is sampled with route-eval.py, not asserted here.
"""
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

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

    @classmethod
    def setUpClass(cls):
        # Copy the Markdown tree once per class instead of once per test: the copy is the slow part.
        cls._tmp = tempfile.TemporaryDirectory()
        cls._base = Path(cls._tmp.name)
        markdown_copy(cls._base)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def check(self, edit_agents=None, edit_cases=None, extra_files=()):
        root = self._base
        agents, cases = root / 'AGENTS.md', root / CASES
        saved = (agents.read_text(encoding='utf-8'), cases.read_text(encoding='utf-8'))
        made = []
        try:
            if edit_agents:
                agents.write_text(edit_agents(saved[0]), encoding='utf-8')
            if edit_cases:
                data = json.loads(saved[1])
                edit_cases(data['cases'])
                cases.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
            for rel in extra_files:
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text('# 孤立文件', encoding='utf-8')
                made.append(target)
            return validator.check_route_cases(root)
        finally:
            agents.write_text(saved[0], encoding='utf-8')
            cases.write_text(saved[1], encoding='utf-8')
            for target in made:
                target.unlink(missing_ok=True)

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

    def test_missing_target_fragment_is_blocked(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '失效目录', 'mustReadUnder': ['not-a-board/']}))
        self.assertTrue(any('not-a-board/' in e for e in errors), errors)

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
        i = self.index(lambda c: any(x.startswith('写实操教程') for x in evaluator.case_rows(c)))
        result = evaluator.score(ROOT, self.cases, {str(i): ['work/domains/training/README.md']})
        self.assertEqual(result['passed'], 0)
        self.assertIn('work/domains/training/standards/tutorial-writing.md', result['failed'][0]['missed'])
        full = evaluator.score(ROOT, self.cases, {str(i): ['work/domains/training/standards/tutorial-writing.md']})
        self.assertEqual(full['passed'], 1)

    def test_pass_through_readme_counts_when_folder_file_is_named(self):
        i = self.index(lambda c: any(x.startswith('视频：') for x in evaluator.case_rows(c)))
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        must, _, through = evaluator.expected(ROOT, self.cases[i], rows)
        readme = 'work/domains/design/video/README.md'
        self.assertIn(readme, through)
        named = {p for p in must if p != readme} | {'work/domains/design/video/promo/README.md'}
        self.assertEqual(evaluator.score(ROOT, self.cases, {str(i): sorted(named)})['passed'], 1)

    def test_required_overlays_and_video_subpages_cannot_be_skipped(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        video = 'work/domains/design/video/common/video-craft/'
        design = 'work/domains/design/common/design-principles/'
        for part, required in [('个人的背书', [design + 'README.md']),
                               ('绘制坐标', [video + 'motion-and-verification.md', video + 'layout-and-sizing.md',
                                         design + 'aesthetic-vocabulary.md', design + 'taste-benchmarks.md']),
                               ('填金智能体', [video + 'layout-and-sizing.md', video + 'motion-and-verification.md',
                                         'work/domains/development/industry-cases/education/tianjin-agent-contest/demo-video.md'])]:
            i = self.index(lambda c: part in c['task'])
            self.assertTrue(self.cases[i].get('usedToFix'))
            full = evaluator.expected(ROOT, self.cases[i], rows)[0]
            self.assertEqual(evaluator.score(ROOT, self.cases, {i: sorted(full)})['passed'], 1)
            for path in required:
                with self.subTest(part=part, path=path):
                    self.assertIn(path, full)
                    result = evaluator.score(ROOT, self.cases, {i: sorted(full - {path})})
                    self.assertIn(path, result['failed'][0]['missed'])

    def test_competition_preview_requires_the_workflow_not_just_matching_folders(self):
        i = self.index(lambda c: '一版AI代码的这个视频' in c['task'])
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        full = evaluator.expected(ROOT, self.cases[i], rows)[0]
        competition = 'work/domains/design/video/promo/competition/'
        code = 'work/domains/design/video/common/code-generation/'
        required = {competition + 'competition-promo-basics.md', competition + 'ai-code-ae-pipeline.md',
                    competition + 'ae-template-layout.md', code + 'workflow.md'}
        self.assertTrue(required <= full)
        self.assertEqual(evaluator.score(ROOT, self.cases, {i: sorted(full)})['passed'], 1)
        substitutes = {competition + 'ai-video-generation.md', code + '3d-scene/camera-motion.md'}
        for dropped in [{path} for path in required] + [required]:
            with self.subTest(dropped=dropped):
                result = evaluator.score(ROOT, self.cases, {i: sorted((full - dropped) | substitutes)})
                self.assertEqual(set(result['failed'][0]['missed']), dropped)

    def test_named_project_requires_its_own_brief_not_a_nearby_record(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        library = 'ai-training/jinan-city-library/'
        for part, target, substitute in [
                ('言剪AI的决赛路演', 'yancut-ai/', 'yancut-ai/case-b3-loading-hotfixes.md'),
                ('言剪AI现在进度', 'yancut-ai/', 'yancut-ai/case-b3-loading-hotfixes.md'),
                ('会员社群的第七节课', 'paid-community-course/',
                 'paid-community-course/revisions/2026-10-21-lesson-7-bug-course-voice-and-structure.md'),
                ('济南市图书馆训练营第4课', library + 'workbuddy-camp/', library + 'bug-repair/README.md')]:
            with self.subTest(part=part):
                i = self.index(lambda c: part in c['task'])
                full = evaluator.expected(ROOT, self.cases[i], rows)[0]
                brief = 'work/projects/' + target + 'README.md'
                self.assertIn(brief, full)
                self.assertEqual(evaluator.score(ROOT, self.cases, {i: sorted(full)})['passed'], 1)
                bad = (full - {brief}) | {'work/projects/' + substitute}
                failed = evaluator.score(ROOT, self.cases, {i: sorted(bad)})['failed'][0]
                self.assertNotIn('nonexistent', failed)
                self.assertIn(brief, failed['missed'])

    def test_project_indexes_and_indirect_links_do_not_exempt_other_projects(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        training = 'work/projects/ai-training/'
        far = [training + 'jinan-cadre-ai/revisions/2026-09-18-tool-panorama-and-work-scenarios.md',
               training + 'jinan-city-library/revisions/2026-08-19-lesson-4-student-material-boundary.md',
               training + 'jinan-city-library/revisions/2026-09-02-miaoda-advanced-course-scenario-driven-updates.md']
        for part in ('言剪AI的决赛路演', '会员社群的第七节课', '项目已经部署到了秒哒', 'Workbuddy AI办公实战训练营'):
            with self.subTest(part=part):
                i = self.index(lambda c: part in c['task'])
                full = sorted(evaluator.expected(ROOT, self.cases[i], rows)[0])
                self.assertLessEqual(len(full) + 3, evaluator.MAX_NAMED)
                self.assertEqual(evaluator.score(ROOT, self.cases, {i: full + far[:2]})['passed'], 1)
                failed = evaluator.score(ROOT, self.cases, {i: full + far})['failed'][0]
                self.assertEqual(failed['overRead']['outsideTask'], sorted(far))
                self.assertNotIn('nonexistent', failed)
        i = self.index(lambda c: '言剪AI现在进度' in c['task'])
        paths = ['work/projects/yancut-ai/README.md', 'work/projects/yancut-ai/case-b3-loading-hotfixes.md']
        self.assertEqual(evaluator.score(ROOT, self.cases, {i: paths + far[:2]})['passed'], 1)

    def test_course_topics_are_explicit_but_commission_alone_does_not_pick_a_session(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        for part, topic in [('会员社群的第七节课', 'building/ai-coding.md'),
                            ('Workbuddy AI办公实战训练营', 'tools/workbuddy.md')]:
            i = self.index(lambda c: part in c['task'])
            full = evaluator.expected(ROOT, self.cases[i], rows)[0]
            self.assertIn('work/domains/training/knowledge-pack/' + topic, full)
            self.assertIn('work/projects/ai-training/sessions-index.md', full)
            self.assertNotIn('work/domains/training/standards/course-types.md', full)
        i = self.index(lambda c: '万融委托的那场企业培训' in c['task'])
        full = evaluator.expected(ROOT, self.cases[i], rows)[0]
        self.assertIn('work/domains/training/standards/courseware-style.md', full)
        self.assertEqual({p for p in full if p.startswith('work/projects/ai-training/') and p.count('/') > 3},
                         {'work/projects/ai-training/wanrong-commissioned/README.md'})

    def test_overlays_alone_still_allow_their_immediate_links(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        i = self.index(lambda c: c['task'] == '帮我画一张流程图')
        design = 'work/domains/design/common/design-principles/'
        full = sorted(evaluator.expected(ROOT, self.cases[i], rows)[0])
        near = [design + name for name in ('color.md', 'information-hierarchy.md', 'images-and-charts.md')]
        self.assertEqual(evaluator.score(ROOT, self.cases, {i: full + near})['passed'], 1)
        far = ['work/domains/design/video/common/ae/ai-ae-collaboration.md',
               'work/domains/design/graphic/ppt/premium-course/README.md',
               'work/domains/design/video/common/video-craft/motion-and-verification.md']
        result = evaluator.score(ROOT, self.cases, {i: full + near + far})
        self.assertEqual(result['failed'][0]['overRead']['outsideTask'], sorted(far))

    def test_observation_log_does_not_expand_the_shared_allowance(self):
        with patch.object(validator, 'markdown_links', return_value={'unrelated.md'}):
            allowed = evaluator.overlays(validator, ROOT, {})
        self.assertEqual(allowed, {'system/repository/observations.md'})

    def test_overlay_does_not_admit_the_whole_design_tree(self):
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        tutorial = next(k for k in rows if k.startswith('写实操教程'))
        broad = next(k for k in rows if k.startswith('任何设计成品'))
        image = next(k for k in rows if k.startswith('任何有画面的东西'))
        far = ['work/domains/design/video/common/ae/ai-ae-collaboration.md',
               'work/domains/design/graphic/ppt/premium-course/README.md',
               'work/domains/design/video/common/video-craft/motion-and-verification.md']
        for additional in (broad, image):
            case = {'task': '复合任务', 'agentsRow': [tutorial, additional]}
            full = sorted(evaluator.expected(ROOT, case, rows)[0])
            self.assertEqual(evaluator.score(ROOT, [case], {0: full})['passed'], 1)
            self.assertEqual(evaluator.score(ROOT, [case], {0: full + far[:2]})['passed'], 1)
            bad = evaluator.score(ROOT, [case], {0: full + far})
            self.assertEqual(bad['failed'][0]['overRead']['outsideTask'], sorted(far))

    def test_negative_only_cannot_pass_with_an_empty_answer(self):
        case = {'task': 'negative only', 'mustNotRead': ['AGENTS.md']}
        result = evaluator.score(ROOT, [case], {'0': []})
        self.assertEqual(result['passed'], 0)
        self.assertTrue(result['failed'][0]['noPositiveExpectation'])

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
        i = self.index(lambda c: any(x.startswith('写实操教程') for x in evaluator.case_rows(c)))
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
        i = self.index(lambda c: any(x.startswith('写实操教程') for x in evaluator.case_rows(c)))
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

    def test_listing_everything_does_not_pass(self):
        # 2026-12-01 review: with only must / must-not checks, naming more files could never hurt.
        i = self.index(lambda c: c.get('agentsRow', '') == '写实操教程、保姆级教程（不管讲什么主题）')
        right = ['work/domains/training/standards/tutorial-writing.md']
        self.assertEqual(evaluator.score(ROOT, self.cases, {str(i): right})['passed'], 1)
        far = ['work/domains/development/tools/miaoda/workflow.md', 'work/domains/design/video/common/ae/ai-ae-collaboration.md',
               'work/domains/other/commercial/quotations/README.md', 'work/domains/design/graphic/ppt/premium-course/README.md']
        result = evaluator.score(ROOT, self.cases, {str(i): right + far})
        self.assertEqual(result['passed'], 0)
        self.assertEqual(len(result['failed'][0]['overRead']['outsideTask']), 4)

    def test_conditional_links_are_allowed_not_required(self):
        # “要写视频提示词再读 Seedance”: a promo video task need not read the prompt guide.
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        conditional = validator.agents_conditional_links((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        video = next(k for k in rows if k.startswith('视频：'))
        seedance = 'work/domains/design/video/common/ai-generation/seedance/README.md'
        self.assertIn(seedance, conditional[video])
        must, _, _ = evaluator.expected(ROOT, {'task': 'x', 'agentsRow': video}, rows, conditional)
        self.assertNotIn(seedance, must)
        courseware = next(k for k in rows if k.startswith('写培训**课件**'))
        self.assertNotIn('work/domains/training/knowledge-pack/README.md', conditional[courseware],
                         'a file the row also asks for without a condition stays required')

    def test_triggered_files_must_each_be_named(self):
        required = {'personal/README.md', 'work/domains/other/commercial/delivery-formats/gov-enterprise-word.md'}
        i = self.index(lambda c: required <= set(c.get('mustRead', [])) and '培训**方案' in str(c.get('agentsRow')))
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        full = evaluator.expected(ROOT, self.cases[i], rows)[0]
        self.assertEqual(evaluator.score(ROOT, self.cases, {i: list(full)})['passed'], 1)
        for path in required:
            score = evaluator.score(ROOT, self.cases, {i: list(full - {path})})
            self.assertEqual(score['failed'][0]['missed'], [path])

    def test_ae_project_edit_needs_video_checks_as_well_as_the_ae_guide(self):
        i = self.index(lambda c: 'AE的工程进行一个替换' in c['task'])
        ae = 'work/domains/design/video/common/ae/ai-ae-collaboration.md'
        check = 'work/domains/design/video/common/video-craft/verification.md'
        self.assertIn(check, evaluator.score(ROOT, self.cases, {i: [ae]})['failed'][0]['missed'])
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        full = evaluator.expected(ROOT, self.cases[i], rows)[0]
        self.assertEqual(evaluator.score(ROOT, self.cases, {i: list(full)})['passed'], 1)
        for path in (ae, check, 'work/domains/design/common/design-principles/README.md'):
            with self.subTest(path=path):
                result = evaluator.score(ROOT, self.cases, {i: list(full - {path})})
                self.assertEqual(result['failed'][0]['missed'], [path])

    def test_publicity_course_needs_the_right_audience_and_topics(self):
        i = self.index(lambda c: '文化品牌专管员' in c['task'])
        base = 'work/domains/training/knowledge-pack/'
        audience = base + 'audiences/publicity-staff.md'
        topics = {base + path for path in ('office/ppt.md', 'publicity/writing.md', 'publicity/visual-design.md')}
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        full = evaluator.expected(ROOT, self.cases[i], rows)[0]
        self.assertEqual(evaluator.score(ROOT, self.cases, {i: list(full)})['passed'], 1)
        wrong = full - {audience} | {base + 'audiences/power-engineering.md'}
        self.assertIn(audience, evaluator.score(ROOT, self.cases, {i: list(wrong)})['failed'][0]['missed'])
        for topic in topics:
            result = evaluator.score(ROOT, self.cases, {i: list(full - {topic})})
            self.assertIn(topic, result['failed'][0]['missed'])
        # The same lesson file covers both brand design and AI imagery (§3).
        visual = base + 'publicity/visual-design.md'
        unrelated = full - {visual} | {base + 'publicity/public-info.md'}
        result = evaluator.score(ROOT, self.cases, {i: list(unrelated)})
        self.assertEqual(result['failed'][0]['missed'], [visual])

    def test_fake_path_and_partial_name_never_satisfy_a_fragment(self):
        path = 'work/domains/training/knowledge-pack/tools/workbuddy.md'
        fake = 'no-such-dir/tools/workbuddy/fake.md'
        cases = [{'task': '指定主题', 'mustReadUnder': ['tools/workbuddy']}] * 3
        score = evaluator.score(ROOT, cases, {0: [fake], 1: [path], 2: [path, fake]})
        self.assertEqual(score['passed'], 1)
        self.assertEqual([x['nonexistent'] for x in score['failed']], [[fake], [fake]])
        self.assertEqual(score['failed'][0]['missed'], ['tools/workbuddy…'])
        for fragment in ('tools/work', 'ools/workbuddy', 'tools/workbuddy/', '/'):
            self.assertFalse(validator.matches_under(path, fragment))

    def test_pass_through_requires_real_path_and_never_overrides_explicit_file(self):
        video = self.index(lambda c: str(c.get('agentsRow')).startswith('视频：'))
        case = {'task': '转接', 'agentsRow': self.cases[video]['agentsRow']}
        rows = validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
        readme = 'work/domains/design/video/README.md'
        base = list(evaluator.expected(ROOT, case, rows)[0] - {readme})
        exact = dict(case, mustRead=[readme])
        score = evaluator.score(ROOT, [case, exact], {0: base + ['work/domains/design/video/fake.md'],
                                                     1: base + ['work/domains/design/video/promo/README.md']})
        self.assertEqual([x['missed'] for x in score['failed']], [[readme], [readme]])

    def test_prompt_limits_denominator_and_rejects_malformed_answers(self):
        path = 'work/domains/training/README.md'
        cases = [{'task': '示例', 'mustRead': [path]}] * 4
        score = evaluator.score(ROOT, cases, {0: [path], 1: path, 2: [None]}, [1, 2, 3])
        self.assertEqual((score['passed'], score['cases']), (0, 3))
        self.assertTrue(all(x.get('invalidAnswer') for x in score['failed'][:2]))
        self.assertTrue(score['failed'][2]['noAnswer'])
        for numbers in ([], [-1], [4]):
            with self.assertRaises(ValueError):
                evaluator.score(ROOT, cases, {}, numbers)

    def test_directory_criteria_do_not_excuse_all_extra_files(self):
        case = {'task': '宽目录', 'mustReadUnder': ['work/domains/']}
        paths = ['work/domains/training/README.md', 'work/domains/training/standards/tutorial-writing.md',
                 'work/domains/design/video/README.md', 'work/domains/design/video/promo/README.md']
        def passed(n):
            return evaluator.score(ROOT, [case], {'0': paths[:n]})['passed']
        self.assertEqual(passed(3), 1)
        self.assertEqual(passed(4), 0)
        case['mustReadUnder'].append('work/domains/training/')
        self.assertEqual(passed(4), 0)
        case['mustReadUnder'] = ['work/domains/training/', 'work/domains/design/']
        self.assertEqual(passed(4), 1)
        case['mustNotReadUnder'] = ['train']
        self.assertEqual(passed(4), 1)
        case['mustNotReadUnder'] = ['training/']
        self.assertEqual(passed(4), 0)

    def test_limit_diagnostics_do_not_change_scores_or_hide_mixed_failures(self):
        paths = sorted(str(p.relative_to(ROOT).as_posix()) for p in
                       (ROOT / 'work/domains/training').rglob('*.md'))[:16]
        self.assertEqual(len(paths), 16)
        case = {'task': '列出文件', 'mustRead': paths}
        other = 'work/domains/design/video/README.md'
        cases = [case, dict(case, mustRead=paths[:15]), dict(case, mustRead=paths + [other]),
                 dict(case, mustNotRead=[paths[0]]), case, case, case, {'task': '无正向条件'}]
        result = evaluator.score(ROOT, cases, {0: paths, 1: paths[:15] + paths[:1], 2: paths, 3: paths,
                                              4: paths + ['never-existed.md'], 5: None, 7: []}, range(8))
        self.assertEqual((result['passed'], result['cases']), (1, 8))
        self.assertEqual(result['failureCounts'], {'namedLimit': 4, 'namedLimitOnly': 1, 'outsideLimit': 0,
                         'missed': 1, 'shouldNotRead': 1, 'nonexistent': 1, 'noAnswer': 1,
                         'invalidAnswer': 1, 'noPositiveExpectation': 1})
        broad = {'task': '同目录过读', 'mustReadUnder': ['work/domains/']}
        result = evaluator.score(ROOT, [broad], {0: paths})
        self.assertEqual(result['failureCounts']['outsideLimit'], 1)
        self.assertEqual(result['failureCounts']['namedLimitOnly'], 0)

    def test_duplicate_json_keys_are_not_silently_overwritten(self):
        with self.assertRaises(ValueError):
            evaluator.parse_answers('{"1": [],"1": ["x"]}')

    def test_condition_words_are_phrases(self):
        # 2026-12-01 review: the single character 时 made required links optional.
        text = ('### 第 2 步\n\n| 任务 | 必读 |\n|---|---|\n'
                '| 甲 | [A](a.md)；同时读[B](b.md)；要写提示词再读[C](c.md)；改功能时，必读[D](d.md) |\n\n### 第 3 步\n')
        self.assertEqual(validator.agents_conditional_links(text)['甲'], {'c.md', 'd.md'})

    def test_sentence_written_in_the_repository_is_not_sampled(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'AGENTS.md').write_text('建委说“帮我做一份课件”时读课件行。', encoding='utf-8')
            cases = [{'task': '帮我做一份课件'}, {'task': '剪一段视频'}]
            self.assertEqual(evaluator.leaked(root, cases), {0})

    def test_tuned_cases_are_excluded_regardless_of_source(self):
        fixed = {i for i, c in enumerate(self.cases) if c.get('usedToFix')}
        self.assertTrue(any(self.cases[i]['from'].startswith('建委原话') for i in fixed))
        self.assertTrue(any(self.cases[i]['from'].startswith('AI 编写') for i in fixed))
        buf = io.StringIO()
        with patch.object(sys, 'argv', ['route-eval.py', 'prompt', '--sample', '0']), redirect_stdout(buf):
            self.assertEqual(evaluator.main(), 0)
        pool = {i for i, c in enumerate(self.cases) if evaluator.has_positive(c)}
        self.assertEqual(set(evaluator.asked(buf.getvalue())), pool - evaluator.leaked(ROOT, self.cases) - fixed)

    def test_real_wording_cases_check_the_board(self):
        real = [c for c in self.cases if c.get('from', '').startswith('建委原话')]
        self.assertTrue(all(c.get('mustNotReadUnder') for c in real), 'every real sentence says which board is wrong')

    def test_cases_without_anything_to_read_are_not_sampled(self):
        self.assertFalse(evaluator.has_positive({'task': 'x', 'mustNotRead': ['a.md']}))
        self.assertTrue(evaluator.has_positive({'task': 'x', 'agentsRow': ['a', 'b']}))

    def test_sandbox_leaves_out_the_answer_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'repo'
            for rel in [CASES, 'system/repository/maintenance/route-eval.py', 'system/repository/maintenance/tests/t.py', 'AGENTS.md']:
                (source / rel).parent.mkdir(parents=True, exist_ok=True)
                (source / rel).write_text('x', encoding='utf-8')
            (source / 'system/repository/usage-log.md').write_text('# 仓库使用日志\n\n| 2026-11-01 | 某单 |\n', encoding='utf-8')
            box = evaluator.sandbox(source, Path(tmp) / 'box')
            self.assertTrue((box / 'AGENTS.md').is_file())
            log = (box / 'system/repository/usage-log.md').read_text(encoding='utf-8')
            self.assertTrue(log.startswith('# 仓库使用日志'), 'links from AGENTS.md still resolve')
            self.assertNotIn('某单', log, 'past tasks are not shown')
            # Removed after scoring; clean refuses folders it did not make, and the copy cannot sit inside the repo.
            with self.assertRaises(SystemExit):
                evaluator.clean(source)
            with self.assertRaises(SystemExit):
                evaluator.sandbox(source, source / 'inner')
            evaluator.clean(box)
            self.assertFalse(box.exists())
            for rel in [CASES, 'system/repository/maintenance/route-eval.py', 'system/repository/maintenance/tests/t.py']:
                self.assertFalse((box / rel).exists(), rel)

    def test_real_wording_cases_are_labelled(self):
        sources = {c.get('from', '').split(' ')[0] for c in self.cases}
        self.assertIn('建委原话', sources)
        self.assertFalse(any(c.get('from') in ('旧路由测试', '入口表示例') for c in self.cases),
                         'AI-written cases must say so')


class RouteCaseShapes(unittest.TestCase):
    """Shape checks for the folder-fragment fields and row-local reachability."""
    check = RouteCases.check

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls._base = Path(cls._tmp.name)
        markdown_copy(cls._base)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_repository_has_folder_assertions(self):
        cases = evaluator.load_cases(ROOT)
        self.assertTrue(any(c.get('mustNotReadUnder') for c in cases))
        self.assertTrue(any(c.get('mustReadUnder') for c in cases))

    def test_bad_fragment_field_is_blocked(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '片段写错', 'mustReadUnder': 'ai-generation/'}))
        self.assertTrue(any('must be lists of non-empty strings' in e for e in errors), errors)
        errors = self.check(edit_cases=lambda c: c.append({'task': '片段为空', 'mustNotReadUnder': ['  ']}))
        self.assertTrue(any('must be lists of non-empty strings' in e for e in errors), errors)

    def test_unknown_excluded_fragment_is_blocked(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '禁读目录拼错', 'mustNotReadUnder': ['no-such-dir/']}))
        self.assertTrue(any('no file matches mustNotReadUnder' in e for e in errors), errors)

    def test_fragment_only_case_is_accepted(self):
        errors = self.check(edit_cases=lambda c: c.append({'task': '只有目录断言', 'mustNotReadUnder': ['/premium-course/']}))
        self.assertFalse(any('只有目录断言' in e for e in errors), errors)

    def test_row_list_is_accepted_and_bad_shape_blocked(self):
        rows = list(validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8')))[:2]
        errors = self.check(edit_cases=lambda c: c.append({'task': '两类任务', 'agentsRow': rows}))
        self.assertFalse(any('两类任务' in e for e in errors), errors)
        errors = self.check(edit_cases=lambda c: c.append({'task': '形状不对', 'agentsRow': [rows[0], 3]}))
        self.assertTrue(any('形状不对' in e for e in errors), errors)

    def test_row_case_must_reach_from_its_own_row(self):
        # The AI-generation guide is reachable from AGENTS.md overall, but not from the training row.
        far = 'work/domains/design/video/common/ai-generation/seedance/README.md'
        row = next(k for k in validator.agents_task_rows((ROOT / 'AGENTS.md').read_text(encoding='utf-8'))
                   if k.startswith('写实操教程'))
        errors = self.check(edit_cases=lambda c: c.append({'task': '教程却要读视频提示词', 'agentsRow': row, 'mustRead': [far]}))
        self.assertTrue(any(far in e and '这一行的链接' in e for e in errors), errors)


if __name__ == '__main__':
    unittest.main()
