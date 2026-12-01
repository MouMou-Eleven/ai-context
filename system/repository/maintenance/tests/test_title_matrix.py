"""Title capability: domain-owned snapshot validation and navigation hiding."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT, load_module, repo_files, skill_metadata_paths, snapshot_roots, write_text

validator = load_module('validate-context')
structure = load_module('sync-structure')
BASE = 'work/domains/self-media/titles/title-matrix'
SKILL = BASE + '/source/skills/title-matrix/SKILL.md'


class DomainSkillSnapshot(unittest.TestCase):
    def test_domain_wrapper_is_validated(self):
        self.assertIn(ROOT / BASE / 'upstream.json', skill_metadata_paths(ROOT))
        self.assertIn(BASE + '/source', snapshot_roots(ROOT))
        self.assertEqual(validator.check_skills(ROOT), [])

    def test_daily_navigation_keeps_domain_entry_and_hides_vendor_internals(self):
        files = repo_files(ROOT)
        tree = structure.build_knowledge(ROOT, files, {})
        def flatten(node):
            return [node['path']] + [path for child in node['children'] for path in flatten(child)]
        paths = flatten(tree)
        self.assertIn(BASE, paths)
        self.assertFalse(any(path.startswith(BASE + '/source') for path in paths))

    def test_missing_domain_runtime_reference_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            metadata = json.loads((ROOT / BASE / 'upstream.json').read_text(encoding='utf-8'))
            write_text(root / BASE / 'upstream.json', json.dumps(metadata))
            write_text(root / BASE / 'README.md', '# Title capability\n')
            write_text(root / SKILL, '# Skill\n')
            errors = validator.check_skills(root)
            self.assertTrue(any('references/platforms.md' in e for e in errors))

    def test_invalid_method_path_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            data = json.loads((ROOT / 'system/repository/navigation/methods.json').read_text(encoding='utf-8'))
            method = next(m for m in data['methods'] if m['id'] == 'title-matrix')
            method['path'] = 'absent-title-reference.md'
            write_text(root / 'system/repository/navigation/methods.json', json.dumps(data))
            write_text(root / 'system/repository/navigation/projects.json', json.dumps({'schemaVersion': 1, 'projects': []}))
            self.assertTrue(any('absent-title-reference.md' in e for e in validator.check_registries(root)))


if __name__ == '__main__':
    unittest.main()
