import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_parallel_1_2(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S1', 'duration': 3, 'failure': 0, 'depends': []}], 'workers': 1, 'approval': False}
        r = simulate(cfg)
        self.assertEqual(r['pipeline_ticks'], 6)
        self.assertEqual(r['worker_utilization'], 100.0)
        self.assertEqual(len(r['timeline']), 2)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['retry_count'], 0)

