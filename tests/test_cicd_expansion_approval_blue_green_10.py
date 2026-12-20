import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_approval_blue_green_10(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 4, 'failure': 0, 'depends': []}], 'strategy': 'blue-green', 'instances': 10, 'approval': False}
        r = simulate(cfg)
        d = r['deployment']
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(d['status'], 'awaiting approval')
        self.assertEqual(d['new_instances'], 0)
        self.assertEqual(d['old_instances'], 10)
        self.assertEqual(d['events'], [])
        self.assertEqual(r['total_ticks'], r['pipeline_ticks'])

