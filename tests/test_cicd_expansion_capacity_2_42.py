import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_capacity_2_42(self):
        cfg = {'workers': 2, 'seed': 42, 'retries': 3, 'stages': [{'name': 'Build', 'duration': 3, 'failure': 30, 'depends': []}, {'name': 'Tests', 'duration': 4, 'failure': 20, 'depends': ['Build']}, {'name': 'Scan', 'duration': 2, 'failure': 10, 'depends': ['Build']}, {'name': 'Package', 'duration': 2, 'failure': 0, 'depends': ['Tests', 'Scan']}]}
        r = simulate(cfg)
        for tick in range(r['pipeline_ticks']):
            active = sum(a['start'] <= tick < a['end'] for a in r['timeline'])
            self.assertLessEqual(active, 2)
        busy = sum(a['end']-a['start'] for a in r['timeline'])
        expected = round(100*busy/(r['pipeline_ticks']*2), 2)
        self.assertEqual(r['worker_utilization'], expected)

