import copy
import json
from pathlib import Path
import unittest
from justice_analysis.core import InvalidCase, audit, compare, report, validate


class DossierTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((Path(__file__).resolve().parents[1] / 'examples/synthetic.json').read_text())

    def test_conflicts_and_missing_evidence(self):
        flags = {(f['claim_id'], f['flag']) for f in audit(self.case)['findings']}
        self.assertIn(('c1', 'conflicting_evidence'), flags)
        self.assertIn(('c2', 'missing_evidence'), flags)

    def test_duplicate_sources_rejected(self):
        self.case['sources'].append(copy.deepcopy(self.case['sources'][0]))
        with self.assertRaises(InvalidCase):
            validate(self.case)

    def test_unknown_reference_rejected(self):
        self.case['claims'][0]['evidence'][0]['source_id'] = 'missing'
        with self.assertRaises(InvalidCase):
            validate(self.case)

    def test_shared_source_family_flag(self):
        self.case['sources'][1]['independence_group'] = 'witness-a'
        self.assertIn('single_source_family', [f['flag'] for f in audit(self.case)['findings']])

    def test_overlapping_intervals_do_not_rank(self):
        self.assertEqual(compare(self.case, {'peace': 1, 'accountability': 1})['status'], 'no_robust_winner')

    def test_missing_data_abstains(self):
        del self.case['remedies'][0]['outcomes']['peace']
        self.assertEqual(compare(self.case, {'peace': 1})['status'], 'abstain')

    def test_disjoint_intervals_have_conditional_winner(self):
        self.case['remedies'][0]['outcomes']['peace']['range'] = [.8, .9]
        self.case['remedies'][1]['outcomes']['peace']['range'] = [.1, .2]
        result = compare(self.case, {'peace': 2})
        self.assertEqual(result['winner'], 'review')
        self.assertEqual(result['intervals']['review'], [.8, .9])

    def test_tied_intervals_do_not_rank(self):
        for remedy in self.case['remedies']:
            remedy['outcomes']['peace']['range'] = [.5, .5]
        self.assertIsNone(compare(self.case, {'peace': 1})['winner'])

    def test_bad_numeric_inputs(self):
        for weight in [float('nan'), float('inf'), -1, True]:
            with self.subTest(weight=weight), self.assertRaises(InvalidCase):
                compare(self.case, {'peace': weight})
        for bounds in [[.8,.2], [-.1,.3], [0,float('nan')], [0,True]]:
            self.case['remedies'][0]['outcomes']['peace']['range'] = bounds
            with self.subTest(bounds=bounds), self.assertRaises(InvalidCase):
                compare(self.case, {'peace':1})

    def test_empty_weights_rejected(self):
        with self.assertRaises(InvalidCase):
            compare(self.case, {})

    def test_status_needs_matching_evidence(self):
        self.case['claims'][1]['status'] = 'supported'
        with self.assertRaises(InvalidCase):
            validate(self.case)

    def test_report_contains_unknowns(self):
        self.assertIn('[unresolved]', report(self.case))
        self.assertIn('independent access record', report(self.case))


if __name__ == '__main__':
    unittest.main()
