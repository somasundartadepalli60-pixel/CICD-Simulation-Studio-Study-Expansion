import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_boundary_8_1_40(self):
        cfg = {'workers': 8, 'retries': 3, 'seed': 2147483647, 'instances': 30, 'health_failure': 0, 'strategy': 'blue-green', 'stages': [{'name': 'S0', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S1', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S2', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S3', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S4', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S5', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S6', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S7', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S8', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S9', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S10', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S11', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S12', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S13', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S14', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S15', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S16', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S17', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S18', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S19', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S20', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S21', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S22', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S23', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S24', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S25', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S26', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S27', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S28', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S29', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S30', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S31', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S32', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S33', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S34', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S35', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S36', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S37', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S38', 'duration': 1, 'failure': 0, 'depends': []}, {'name': 'S39', 'duration': 1, 'failure': 0, 'depends': []}]}
        r = simulate(cfg)
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(r['pipeline_ticks'], 5)
        self.assertEqual(r['total_ticks'], 6)
        self.assertEqual(r['deployment']['new_instances'], 30)
        self.assertEqual(r['retry_count'], 0)

