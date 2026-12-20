import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_sequential_3_10(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 10, 'failure': 0, 'depends': []}, {'name': 'S1', 'duration': 10, 'failure': 0, 'depends': ['S0']}, {'name': 'S2', 'duration': 10, 'failure': 0, 'depends': ['S1']}], 'workers': 4, 'approval': False}
        r = simulate(cfg)
        self.assertEqual(r['pipeline_ticks'], 30)
        self.assertEqual(len(r['timeline']), 3)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['worker_utilization'], 25.0)
        self.assertEqual(r['retry_count'], 0)
        self.assertEqual(r['deployment']['status'], 'awaiting approval')

