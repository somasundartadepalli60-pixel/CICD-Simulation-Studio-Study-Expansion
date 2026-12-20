import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_cycle_3(self):
        with self.assertRaisesRegex(ValueError, 'Dependency cycle'):
            validate({'stages': [{'name': 'S0', 'duration': 2, 'failure': 0, 'depends': ['S1']}, {'name': 'S1', 'duration': 2, 'failure': 0, 'depends': ['S2']}, {'name': 'S2', 'duration': 2, 'failure': 0, 'depends': ['S0']}]})

