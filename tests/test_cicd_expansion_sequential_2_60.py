import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_sequential_2_60(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 60, 'failure': 0, 'depends': []}, {'name': 'S1', 'duration': 60, 'failure': 0, 'depends': ['S0']}], 'workers': 4, 'approval': False}
        r = simulate(cfg)
        self.assertEqual(r['pipeline_ticks'], 120)
        self.assertEqual(len(r['timeline']), 2)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['worker_utilization'], 25.0)
        self.assertEqual(r['retry_count'], 0)
        self.assertEqual(r['deployment']['status'], 'awaiting approval')

