import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_configuration_blue_green_2(self):
        cfg = {'strategy': 'blue-green', 'workers': 2, 'stages': [{'name': 'Build', 'duration': 2, 'failure': 0, 'depends': []}, {'name': 'Test', 'duration': 3, 'failure': 0, 'depends': ['Build']}]}
        original = copy.deepcopy(cfg)
        normalized, stages = validate(cfg)
        simulate(cfg)
        compare(cfg)
        self.assertEqual(cfg, original)
        self.assertEqual(normalized['stages'], original['stages'])
        self.assertEqual(stages['Test'].depends, ('Build',))

