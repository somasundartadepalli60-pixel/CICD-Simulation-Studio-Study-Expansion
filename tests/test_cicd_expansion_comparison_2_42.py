import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_comparison_2_42(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}], 'instances': 2, 'seed': 42, 'health_failure': 0}
        rows = compare(cfg)
        self.assertEqual([x['name'] for x in rows], ['rolling', 'blue-green', 'canary'])
        for row in rows:
            self.assertEqual(row['result'], simulate(dict(cfg, strategy=row['name'])))
            self.assertEqual(row['result']['deployment']['status'], 'deployed')
        self.assertLessEqual(rows[1]['result']['total_ticks'], rows[0]['result']['total_ticks'])
        self.assertLessEqual(rows[2]['result']['total_ticks'], rows[0]['result']['total_ticks'])

