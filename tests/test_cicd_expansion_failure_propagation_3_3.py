import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_failure_propagation_3_3(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 2, 'failure': 100, 'depends': []}, {'name': 'S1', 'duration': 2, 'failure': 0, 'depends': ['S0']}, {'name': 'S2', 'duration': 2, 'failure': 0, 'depends': ['S1']}], 'retries': 3}
        r = simulate(cfg)
        self.assertEqual(r['states']['S0'], 'failed')
        self.assertEqual(list(r['states'].values()).count('skipped'), 2)
        self.assertEqual(sum(r['attempts'].values()), 4)
        self.assertFalse(r['pipeline_passed'])
        self.assertEqual(r['deployment']['events'], [])

