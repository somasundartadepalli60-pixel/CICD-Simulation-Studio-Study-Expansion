import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_deployment_state_rolling_100_0(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}], 'strategy': 'rolling', 'health_failure': 100, 'rollback': False, 'instances': 10, 'seed': 42}
        r = simulate(cfg)
        d = r['deployment']
        self.assertEqual(d['new_instances'] + d['old_instances'], 10)
        self.assertTrue(0 <= d['new_instances'] <= 10)
        self.assertTrue(0 <= d['old_instances'] <= 10)
        self.assertEqual(d['end'], r['total_ticks'])
        for event in d['events']:
            self.assertTrue(0 <= event['new_instances'] <= 10)
        if d['status'] == 'rolled back':
            self.assertEqual(d['new_instances'], 0)
        if d['status'] == 'deployed':
            self.assertEqual(d['old_instances'], 0)

