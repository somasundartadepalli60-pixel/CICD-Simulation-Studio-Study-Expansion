import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_failed_release_rolling_20(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}], 'strategy': 'rolling', 'instances': 20, 'health_failure': 100, 'rollback': False}
        r = simulate(cfg)
        d = r['deployment']
        self.assertEqual(d['status'], 'failed')
        self.assertEqual(d['new_instances'], 1)
        self.assertEqual(d['old_instances'], 19)
        self.assertEqual(len(d['events']), 1)
        self.assertEqual(r['total_ticks'], 3)

