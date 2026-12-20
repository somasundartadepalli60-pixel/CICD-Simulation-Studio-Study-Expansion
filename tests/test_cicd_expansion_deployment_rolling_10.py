import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_deployment_rolling_10(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}], 'strategy': 'rolling', 'instances': 10, 'health_failure': 0}
        r = simulate(cfg)
        d = r['deployment']
        self.assertEqual(d['status'], 'deployed')
        self.assertEqual(d['new_instances'], 10)
        self.assertEqual(d['old_instances'], 0)
        self.assertEqual([e['batch'] for e in d['events']], [1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(r['total_ticks'], 12)
        self.assertTrue(all(e['healthy'] for e in d['events']))

