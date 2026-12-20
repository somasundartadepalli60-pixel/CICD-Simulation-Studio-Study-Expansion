import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_dependencies_1_9(self):
        cfg = {'stages': [{'name': 'Root', 'duration': 2, 'failure': 0, 'depends': []}, {'name': 'B0', 'duration': 1, 'failure': 0, 'depends': ['Root']}, {'name': 'B1', 'duration': 2, 'failure': 0, 'depends': ['Root']}, {'name': 'B2', 'duration': 3, 'failure': 0, 'depends': ['Root']}, {'name': 'B3', 'duration': 4, 'failure': 0, 'depends': ['Root']}, {'name': 'B4', 'duration': 5, 'failure': 0, 'depends': ['Root']}, {'name': 'B5', 'duration': 6, 'failure': 0, 'depends': ['Root']}, {'name': 'B6', 'duration': 7, 'failure': 0, 'depends': ['Root']}, {'name': 'B7', 'duration': 8, 'failure': 0, 'depends': ['Root']}, {'name': 'B8', 'duration': 9, 'failure': 0, 'depends': ['Root']}, {'name': 'Join', 'duration': 3, 'failure': 0, 'depends': ['B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8']}], 'workers': 1, 'approval': False}
        r = simulate(cfg)
        rows = {x['stage']: x for x in r['timeline']}
        for s in cfg['stages']:
            for dependency in s['depends']:
                self.assertLessEqual(rows[dependency]['end'], rows[s['name']]['start'])
        self.assertTrue(r['pipeline_passed'])
        self.assertEqual(rows['Join']['end'], r['pipeline_ticks'])

