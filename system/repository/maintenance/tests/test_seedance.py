"""Seedance template library: evidence-preserving lookup (which template a task needs is in template-guide.md)."""
import importlib.util
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT

BASE = 'work/domains/design/video/common/ai-generation/seedance/awesome-seedance'
SKILL = BASE + '/source/agents/skills/seedance-prompt-library/SKILL.md'
spec = importlib.util.spec_from_file_location('seedance_lookup', ROOT / BASE / 'lookup.py')
lookup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lookup)


class SeedanceEvidence(unittest.TestCase):
    def test_degraded_case_keeps_original_verdict_and_provenance(self):
        result = lookup.lookup(case='seedance-25-diner-frozen-time-rewind')['case']
        original = next(c for c in lookup.read_json('data/cases.json')['cases'] if c['slug'] == result['slug'])
        self.assertEqual(result, original)
        self.assertEqual(result['retests'][0]['verdict'], 'degraded')
        self.assertTrue(result['sourceUrl'].startswith('https://'))

    def test_untested_case_is_not_upgraded(self):
        case = next(c for c in lookup.read_json('data/cases.json')['cases'] if not c.get('retests'))
        self.assertEqual(lookup.lookup(case=case['slug'])['case'], case)

    def test_selected_templates_include_real_bounded_anchors(self):
        for template in ['product-commercial-shotlist', 'storyboard-grid-to-video']:
            result = lookup.lookup(template=template)
            self.assertEqual(result['template']['id'], template)
            self.assertGreater(len(result['anchorCases']), 0)
            self.assertLessEqual(len(result['anchorCases']), 2)
            self.assertEqual(result['missingAnchorSlugs'], [])
            self.assertTrue(all(c['promptFull'] for c in result['anchorCases']))

    def test_unknown_identifier_fails_instead_of_substituting(self):
        with self.assertRaises(ValueError):
            lookup.lookup(case='not-a-real-case')
        with self.assertRaises(ValueError):
            lookup.lookup(template='../../unrelated')


if __name__ == '__main__':
    unittest.main()
