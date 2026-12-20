import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_recommendations_4_0_100(self):
        cfg = {'workers': 4, 'approval': False, 'health_failure': 100, 'rollback': True, 'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}]}
        r = simulate(cfg)
        tips = ' '.join(r['recommendations']).lower()
        self.assertTrue(r['recommendations'])
        if cfg['workers'] == 1:
            self.assertIn('parallel execution', tips)
        if not cfg['approval']:
            self.assertIn('approval gate', tips)
        elif cfg['health_failure'] == 100:
            self.assertIn('previous version restored', tips)

