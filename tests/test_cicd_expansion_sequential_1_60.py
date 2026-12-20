import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_sequential_1_60(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 60, 'failure': 0, 'depends': []}], 'workers': 4, 'approval': False}
        r = simulate(cfg)
        self.assertEqual(r['pipeline_ticks'], 60)
        self.assertEqual(len(r['timeline']), 1)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['worker_utilization'], 25.0)
        self.assertEqual(r['retry_count'], 0)
        self.assertEqual(r['deployment']['status'], 'awaiting approval')

