import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

MAINTENANCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAINTENANCE))
from context_common import ROOT, clean_git_environment, git, load_module, markdown_targets, repo_files, write_text

validator = load_module('validate-context')
structure = load_module('sync-structure')
hook = load_module('pre-commit')
navigation = load_module('sync-navigation')


class ContentValidation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        write_text(self.root / name, text)

    def test_broken_link_is_error_but_fenced_examples_are_not_links(self):
        self.write('README.md', '[missing](missing.md)\n```md\n[example](not-real.md)\n```\n')
        errors = validator.check_links(self.root, ['README.md'])
        self.assertEqual(len(errors), 1)
        self.assertIn('missing.md', errors[0])

    def test_link_with_balanced_parentheses(self):
        self.write('report(v2).md', '# Report\n')
        self.write('README.md', '[report](./report(v2).md)\n')
        self.assertEqual(validator.check_links(self.root, ['README.md']), [])

    def test_link_outside_repo_is_rejected(self):
        self.write('README.md', '[escape](../outside.md)\n')
        self.assertTrue(validator.check_links(self.root, ['README.md']))

    def test_file_requires_nearest_readme_index(self):
        self.write('README.md', '[area](area/README.md)\n')
        self.write('area/README.md', '# Area\n')
        self.write('area/lesson.md', '# Lesson\n')
        names = ['README.md', 'area/README.md', 'area/lesson.md']
        self.assertTrue(any('lesson.md' in item for item in validator.check_indexes(self.root, names)))
        self.write('area/README.md', '[lesson](lesson.md)\n')
        self.assertEqual(validator.check_indexes(self.root, names), [])

    def test_invalid_registry_path_is_rejected(self):
        self.write('system/repository/navigation/methods.json', json.dumps({'schemaVersion': 1, 'methods': []}))
        self.write('system/repository/navigation/projects.json', json.dumps({'schemaVersion': 1, 'projects': [{'id': 'bad', 'name': 'Bad', 'entry': 'absent.md'}]}))
        self.assertTrue(any('absent.md' in item for item in validator.check_registries(self.root)))

    def test_new_case_requires_registration(self):
        self.write('system/repository/navigation/methods.json', json.dumps({'schemaVersion': 1, 'methods': []}))
        self.write('system/repository/navigation/projects.json', json.dumps({'schemaVersion': 1, 'projects': [], 'cases': []}))
        self.write('work/projects/cases/new-case.md', '# New case\n')
        self.assertTrue(any('missing registry entry: work/projects/cases/new-case.md' in item for item in validator.check_registries(self.root)))

    def test_skill_requires_capability_and_authorship_metadata(self):
        base = 'work/domains/other/skills/sample/'
        self.write(base + 'README.md', '# Skill\n')
        self.write(base + 'skill/SKILL.md', '# Skill source\n')
        self.write(base + 'upstream.json', json.dumps({'schemaVersion': 1, 'id': 'sample', 'origin': 'internal', 'sourcePath': 'skill', 'storageMode': 'skill-snapshot', 'documentationReviewedAt': '2026-09-12'}))
        errors = validator.check_skills(self.root)
        self.assertTrue(any('capabilities' in item for item in errors))
        self.assertTrue(any('authorship' in item for item in errors))
        self.assertTrue(any('syncedAt' in item for item in errors))
        self.assertTrue(any('workflowRevision' in item for item in errors))

    def test_git_helper_does_not_reuse_another_repository_environment(self):
        original = self.root / 'original'
        fixture = self.root / 'fixture'
        original.mkdir()
        fixture.mkdir()
        git(original, 'init', '-q')
        write_text(original / 'original.txt', 'original')
        git(original, 'add', '.')
        original_tree = git(original, 'write-tree')
        with patch.dict(os.environ, {'GIT_DIR': str(original / '.git'), 'GIT_WORK_TREE': str(original), 'GIT_INDEX_FILE': str(original / '.git/index')}):
            git(fixture, 'init', '-q')
            self.assertTrue((fixture / '.git').is_dir())
            write_text(fixture / 'fixture.txt', 'fixture')
            git(fixture, 'add', '.')
            self.assertEqual(git(original, 'write-tree'), original_tree)
            self.assertNotIn('GIT_DIR', clean_git_environment())

    def test_hook_runtime_probe_selects_a_working_interpreter(self):
        shell = shutil.which('sh')
        if shell is None and shutil.which('git'):
            guess = Path(shutil.which('git')).resolve().parents[1] / 'bin/sh.exe'
            if guess.is_file():
                shell = str(guess)
        if shell is None:
            self.skipTest('Git POSIX shell is not available')
        result = subprocess.run([shell, str(MAINTENANCE / 'git-hooks/run-python'), '-c', 'import sys; print(sys.version_info >= (3, 10))'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'True')

    def test_tree_and_html_drift_are_both_detected(self):
        self.write('system/repository/navigation/STRUCTURE.md', '# Structure\n```text\nai-context/\n```\n*确认：2026-09-12*\n')
        self.write('system/repository/navigation/STRUCTURE.html', 'old')
        self.write('system/repository/maintenance/structure-descriptions.json', json.dumps({'schemaVersion': 1, 'confirmedDate': '2026-09-12', 'descriptions': {}}))
        self.write('system/repository/maintenance/structure-viewer.template.html', '__STRUCTURE_DATA_BASE64__ __KNOWLEDGE_DATA_BASE64__ __SOURCE_SHA256__ __CONFIRMED_DATE__')
        structure.sync(root=self.root)
        self.assertEqual(structure.sync(check=True, root=self.root), [])
        self.write('new.md', '# New material\n')
        self.assertEqual(set(structure.sync(check=True, root=self.root)), {'system/repository/navigation/STRUCTURE.md', 'system/repository/navigation/STRUCTURE.html'})
        structure.sync(root=self.root)
        self.write('system/repository/navigation/STRUCTURE.html', 'tampered')
        self.assertEqual(structure.sync(check=True, root=self.root), ['system/repository/navigation/STRUCTURE.html'])

    def test_knowledge_view_has_four_roots_without_readme_or_skill_sources(self):
        files = ['personal/README.md', 'brain/README.md', 'work/README.md', 'system/README.md',
                 'work/projects/cases/README.md', 'work/projects/cases/demo.md', 'work/domains/other/skills/demo/README.md',
                 'work/domains/other/skills/demo/upstream.json', 'work/domains/other/skills/demo/skill/SKILL.md', 'system/repository/maintenance/check.py']
        for name in files:
            self.write(name, '# Test\n')
        self.write('work/domains/other/skills/demo/upstream.json', json.dumps({'sourcePath': 'skill'}))
        tree = structure.build_knowledge(self.root, files, {})
        self.assertEqual([node['path'] for node in tree['children']], ['personal', 'brain', 'work', 'system'])
        paths = []
        def collect(node):
            paths.append(node['path'])
            for child in node['children']:
                collect(child)
        collect(tree)
        self.assertIn('work/projects/cases/demo.md', paths)
        self.assertIn('work/domains/other/skills/demo', paths)
        self.assertFalse(any(path.endswith('README.md') or '/skill/' in path or path.endswith('.py') for path in paths))

    def test_new_navigation_entry_requires_authored_chinese_purpose(self):
        files = ['personal/README.md', 'personal/new.md']
        self.write(files[0], '# 个人信息\n')
        self.write(files[1], '# 新经历\n')
        data = {'descriptions': {'personal': '了解身份与经历'}}
        metadata = 'system/repository/maintenance/structure-descriptions.json'
        self.write(metadata, json.dumps(data))
        self.assertTrue(any('personal/new.md' in e for e in structure.check_descriptions(self.root, files)))
        for bad in ['', 'New experience', '新经历', '待补充']:
            data['descriptions']['personal/new.md'] = bad
            self.write(metadata, json.dumps(data))
            self.assertTrue(structure.check_descriptions(self.root, files), bad)
        data['descriptions']['personal/new.md'] = '记录新阶段发生的事件及其时间依据'
        self.write(metadata, json.dumps(data))
        self.assertEqual(structure.check_descriptions(self.root, files), [])

    def test_description_is_not_silently_hidden_when_equal_to_title(self):
        self.write('personal/README.md', '# 个人信息\n')
        tree = structure.build_knowledge(self.root, ['personal/README.md'], {'descriptions': {'personal': '个人信息'}})
        self.assertEqual(tree['children'][0]['description'], '个人信息')

    def test_full_tree_english_reference_gets_chinese_description(self):
        self.write('vendor/README.md', '# External Skill Reference\n')
        self.assertIn('说明文档', structure.description(self.root, 'vendor/README.md', {}))

    def test_repository_daily_navigation_has_no_missing_purposes(self):
        self.assertEqual(structure.check_descriptions(ROOT, repo_files(ROOT)), [])

    def test_related_asset_generation_uses_registry_and_removes_old_rows(self):
        self.write('system/repository/navigation/methods.json', json.dumps({'schemaVersion': 1, 'methods': []}))
        registry = {'projects': [], 'cases': [{'id': 'demo', 'name': 'Demo', 'domain': 'Design', 'entry': 'work/projects/cases/demo.md', 'domainEntries': ['work/domains/design/README.md']}]}
        self.write('system/repository/navigation/projects.json', json.dumps(registry))
        for name in ['personal/business-overview.md', 'work/projects/README.md', 'work/projects/cases/README.md', 'work/projects/archive/README.md', 'work/domains/design/README.md']:
            self.write(name, '# Entry\n')
        navigation.sync(root=self.root)
        path = self.root / 'work/domains/design/README.md'
        self.assertEqual((self.root / 'personal/business-overview.md').read_text(encoding='utf-8'), '# Entry\n')
        self.assertIn('[Demo](../../projects/cases/demo.md)', path.read_text(encoding='utf-8'))
        registry['cases'][0]['domainEntries'] = []
        self.write('system/repository/navigation/projects.json', json.dumps(registry))
        navigation.sync(root=self.root)
        self.assertNotIn('[Demo]', path.read_text(encoding='utf-8'))

    def test_personal_navigation_uses_confirmed_priority(self):
        names = ['business-overview.md', 'credentials.md', 'profile.md', 'timeline.md']
        files = ['personal/README.md'] + ['personal/' + name for name in names]
        for name in files:
            self.write(name, '# Entry\n')
        metadata = json.loads((ROOT / 'system/repository/maintenance/structure-descriptions.json').read_text(encoding='utf-8'))
        tree = structure.build_knowledge(self.root, files, metadata)
        self.assertEqual([node['path'] for node in tree['children'][0]['children']],
                         ['personal/' + name for name in ['profile.md', 'timeline.md', 'credentials.md', 'business-overview.md']])

    def test_write_flow_requires_capability_evidence_discovery(self):
        policy = json.loads((ROOT / 'system/repository/maintenance/validation-policy.json').read_text(encoding='utf-8'))
        self.assertIn('system/repository/capability-evidence.md',
                      policy['requiredLinks']['system/repository/ingestion-workflow.md'])

    def test_git_inherited_environment_preserves_empty_config_and_index(self):
        with patch.dict(os.environ, {'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'safe.directory', 'GIT_CONFIG_VALUE_0': '', 'GIT_INDEX_FILE': 'test-index'}):
            with patch('context_common.subprocess.check_output', return_value=b'') as call:
                git(self.root, 'ls-files', inherit_repository_env=True)
        inherited = call.call_args.kwargs['env']
        self.assertEqual(inherited['GIT_CONFIG_VALUE_0'], '')
        self.assertEqual(inherited['GIT_CONFIG_COUNT'], '1')
        self.assertEqual(inherited['GIT_INDEX_FILE'], 'test-index')

    def test_staged_snapshot_ignores_unstaged_repairs_and_does_not_stage(self):
        git(self.root, 'init', '-q')
        git(self.root, 'config', 'core.autocrlf', 'false')
        self.write('value.txt', 'bad')
        self.write('system/repository/maintenance/validate-context.py', "from pathlib import Path\nraise SystemExit(0 if Path('value.txt').read_text() == 'good' else 1)\n")
        self.write('system/repository/maintenance/tests/test_empty.py', 'import unittest\n')
        git(self.root, 'add', '.')
        index_before = git(self.root, 'write-tree')
        self.write('value.txt', 'good')
        self.write('system/repository/maintenance/validate-context.py', 'raise SystemExit(0)\n')
        self.assertNotEqual(hook.check_staged(self.root), 0)
        self.assertEqual(git(self.root, 'write-tree'), index_before)
        self.assertEqual((self.root / 'value.txt').read_text(), 'good')


if __name__ == '__main__':
    unittest.main()
