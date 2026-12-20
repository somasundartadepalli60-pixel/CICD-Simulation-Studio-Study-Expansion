import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_parallel_2_8(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S1', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S2', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S3', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S4', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S5', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S6', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S7', 'duration': 3, 'failure': 0, 'depends': []}], 'workers': 2, 'approval': False}
        r = simulate(cfg)
        self.assertEqual(r['pipeline_ticks'], 12)
        self.assertEqual(r['worker_utilization'], 100.0)
        self.assertEqual(len(r['timeline']), 8)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['retry_count'], 0)

