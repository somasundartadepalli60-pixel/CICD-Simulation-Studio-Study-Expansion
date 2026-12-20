import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_rollback_blue_green_1(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}], 'strategy': 'blue-green', 'instances': 1, 'health_failure': 100, 'rollback': True}
        r = simulate(cfg)
        d = r['deployment']
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(d['status'], 'rolled back')
        self.assertEqual(d['new_instances'], 0)
        self.assertEqual(d['old_instances'], 1)
        self.assertEqual(len(d['events']), 2)
        self.assertFalse(d['events'][0]['healthy'])
        self.assertEqual(d['events'][-1]['action'], 'rollback to previous version')
        self.assertEqual(r['total_ticks'], 4)

