import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_isolation_1_10_3(self):
        cfg = {'workers': 1, 'retries': 3, 'stages': [{'name': 'Failing', 'duration': 10, 'failure': 100, 'depends': []}, {'name': 'Blocked', 'duration': 2, 'failure': 0, 'depends': ['Failing']}, {'name': 'Independent', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'IndependentChild', 'duration': 2, 'failure': 0, 'depends': ['Independent']}]}
        r = simulate(cfg)
        self.assertEqual(r['states']['Failing'], 'failed')
        self.assertEqual(r['states']['Blocked'], 'skipped')
        self.assertEqual(r['states']['Independent'], 'passed')
        self.assertEqual(r['states']['IndependentChild'], 'passed')
        self.assertEqual(r['attempts']['Blocked'], 0)
        self.assertFalse(r['pipeline_passed'])

