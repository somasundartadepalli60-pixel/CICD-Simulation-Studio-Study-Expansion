import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_parallel_1_16(self):
        cfg = {'stages': [{'name': 'S0', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S1', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S2', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S3', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S4', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S5', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S6', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S7', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S8', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S9', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S10', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S11', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S12', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S13', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S14', 'duration': 3, 'failure': 0, 'depends': []}, {'name': 'S15', 'duration': 3, 'failure': 0, 'depends': []}], 'workers': 1, 'approval': False}
        r = simulate(cfg)
        self.assertEqual(r['pipeline_ticks'], 48)
        self.assertEqual(r['worker_utilization'], 100.0)
        self.assertEqual(len(r['timeline']), 16)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['retry_count'], 0)

