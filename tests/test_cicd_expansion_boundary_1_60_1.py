import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_boundary_1_60_1(self):
        cfg = {'workers': 1, 'retries': 3, 'seed': 2147483647, 'instances': 30, 'health_failure': 0, 'strategy': 'blue-green', 'stages': [{'name': 'S0', 'duration': 60, 'failure': 0, 'depends': []}]}
        r = simulate(cfg)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['pipeline_ticks'], 60)
        self.assertEqual(r['total_ticks'], 61)
        self.assertEqual(r['deployment']['new_instances'], 30)
        self.assertEqual(r['retry_count'], 0)

