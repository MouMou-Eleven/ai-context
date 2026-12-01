"""Method registry lifecycle: methods.json generates short cards in README files; bodies stay in one file.

Which task reads which method is decided by AGENTS.md and README text, not by this registry
(keyword triggers were removed on 2026-12-01). These tests do not grade generated prose.
"""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT, load_module, write_text

navigation = load_module('sync-navigation')
validator = load_module('validate-context')
CATALOG = 'system/repository/navigation/methods.json'
TECHNICAL = 'problem-driven-explanation'


class MethodRegistry(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.catalog = json.loads((ROOT / CATALOG).read_text(encoding='utf-8-sig'))
        self.method = next(method for method in self.catalog['methods'] if method['id'] == TECHNICAL)
        paths = {'work/projects/README.md', 'work/projects/cases/README.md', 'work/projects/archive/README.md'}
        for method in self.catalog['methods']:
            paths.update([method['path'], method['evidence'], *method['entryPoints']])
        for path in paths:
            write_text(self.root / path, '# Fixture\n')
        projects = []
        for folder in sorted((self.root / 'work/projects').iterdir()):
            if folder.is_dir() and folder.name not in {'archive', 'cases'}:
                if not (folder / 'README.md').is_file():
                    write_text(folder / 'README.md', '# Fixture\n')
                projects.append({'id': folder.name, 'name': folder.name, 'domain': 'Fixture',
                                 'entry': (folder / 'README.md').relative_to(self.root).as_posix()})
        write_text(self.root / 'system/repository/navigation/projects.json',
                   json.dumps({'schemaVersion': 1, 'projects': projects, 'cases': [], 'archivedProjects': []}))
        self.save()

    def save(self):
        write_text(self.root / CATALOG, json.dumps(self.catalog, ensure_ascii=False))

    def test_valid_registry(self):
        self.assertEqual(validator.check_registries(self.root), [])

    def test_new_method_works_by_registration_without_code_change(self):
        extra = copy.deepcopy(self.method)
        extra.update(id='new-example', label='New example', path='work/domains/training/standards/comparison-example.md')
        self.catalog['methods'].append(extra)
        write_text(self.root / extra['path'], '# Example body that must not be copied into entries\n')
        self.save()
        self.assertEqual(validator.check_registries(self.root), [])
        outputs = navigation.outputs(self.root)
        self.assertIn('[New example]', outputs[extra['entryPoints'][0]])
        self.assertNotIn('Example body that must not be copied', outputs[extra['entryPoints'][0]])

    def test_generation_removes_withdrawn_relationships_and_retired_method(self):
        navigation.sync(root=self.root)
        former_entry = self.method['entryPoints'].pop(0)
        self.save()
        navigation.sync(root=self.root)
        self.assertNotIn(self.method['label'], (self.root / former_entry).read_text(encoding='utf-8'))
        remaining_entry = self.method['entryPoints'][0]
        for status in ['candidate', 'retired']:
            self.method['status'] = status
            self.save()
            navigation.sync(root=self.root)
            self.assertNotIn(self.method['label'], (self.root / remaining_entry).read_text(encoding='utf-8'))
        self.assertEqual(navigation.sync(check=True, root=self.root), [])

    def test_bad_method_metadata_is_rejected_without_crashing(self):
        cases = [
            ('evidence', None, 'Method needs evidence'),
            ('evidence', '../outside.md', 'outside repository'),
            ('entryPoints', ['AGENTS.md'], 'README files'),
            ('entryPoints', [], 'README files'),
            ('confirmedAt', 'not-a-date', 'ISO confirmedAt'),
            ('status', 'maybe', 'valid status'),
            ('id', [], 'Duplicate or missing registry id'),
        ]
        original = copy.deepcopy(self.method)
        for field, value, message in cases:
            with self.subTest(field=field, value=value):
                self.method.clear()
                self.method.update(copy.deepcopy(original))
                self.method[field] = value
                self.save()
                self.assertTrue(any(message in error for error in validator.check_registries(self.root)),
                                validator.check_registries(self.root))

    def test_malformed_method_collection_has_clear_error(self):
        for value, message in [(None, 'Invalid registry schema'), ([None], 'must be an object')]:
            self.catalog['methods'] = value
            self.save()
            self.assertTrue(any(message in error for error in validator.check_registries(self.root)))

    def test_registry_has_no_trigger_fields(self):
        # AGENTS.md and README text decide when a method applies; keyword triggers must not creep back.
        catalog = json.loads((ROOT / CATALOG).read_text(encoding='utf-8-sig'))
        for method in catalog['methods']:
            for field in ['whenAny', 'whenAll', 'excludeAny', 'selectedAny', 'intents', 'readWhen']:
                self.assertNotIn(field, method, method['id'])


if __name__ == '__main__':
    unittest.main()
