import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from justice_analysis.core import InvalidCase, report, sensitivity

ROOT = Path(__file__).resolve().parents[1]


class SensitivityTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((ROOT / 'examples/synthetic.json').read_text())

    def test_priority_change_can_reverse_winner(self):
        for option, accountability, peace in zip(self.case['remedies'], [.9, .1], [.1, .9]):
            option['outcomes']['accountability']['range'] = [accountability, accountability]
            option['outcomes']['peace']['range'] = [peace, peace]
        original = copy.deepcopy(self.case)
        result = sensitivity(self.case, {'a': {'accountability': 4, 'peace': 1}, 'p': {'accountability': 1, 'peace': 4}})
        self.assertEqual(result['scenarios']['a']['winner'], 'review')
        self.assertEqual(result['scenarios']['p']['winner'], 'sanction')
        self.assertIsNone(result['winner'])
        self.assertEqual(self.case, original)

    def test_stability_requires_winner_in_every_scenario(self):
        for criterion in ['accountability', 'peace']:
            self.case['remedies'][0]['outcomes'][criterion]['range'] = [.8, .9]
            self.case['remedies'][1]['outcomes'][criterion]['range'] = [.1, .2]
        result = sensitivity(self.case, {'a': {'accountability': 1}, 'p': {'peace': 1}})
        self.assertEqual(result['status'], 'stable_across_supplied_scenarios')
        self.assertEqual(result['winner'], 'review')

    def test_missing_data_in_one_scenario_prevents_stability(self):
        result = sensitivity(self.case, {'a': {'accountability': 1}, 'missing': {'unknown': 1}})
        self.assertIsNone(result['winner'])
        self.assertEqual(result['scenarios']['missing']['status'], 'abstain')

    def test_invalid_scenarios_rejected(self):
        for scenarios in [{}, [], {'': {'peace': 1}}, {'bad': {'peace': -1}}]:
            with self.subTest(scenarios=scenarios), self.assertRaises(InvalidCase):
                sensitivity(self.case, scenarios)

    def test_report_contains_source_passages_and_alternatives(self):
        result = report(self.case)
        for expected in ['synthetic:record-1', 'paragraph 1', 'synthetic:log-1', 'row 4', 'Administrative failure', 'Independent review', 'source family: witness-a']:
            self.assertIn(expected, result)

    def test_cli_sensitivity(self):
        process = subprocess.run([sys.executable, '-m', 'justice_analysis', 'sensitivity', 'examples/synthetic.json', '--scenarios', 'examples/weight-scenarios.json'], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(len(json.loads(process.stdout)['scenarios']), 3)

    def test_cli_requires_scenario_file(self):
        process = subprocess.run([sys.executable, '-m', 'justice_analysis', 'sensitivity', 'examples/synthetic.json'], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(process.returncode, 2)
        self.assertIn('requires --scenarios', process.stderr)
