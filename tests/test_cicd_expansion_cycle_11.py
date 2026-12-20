import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_cycle_11(self):
        with self.assertRaisesRegex(ValueError, 'Dependency cycle'):
            validate({'stages': [{'name': 'S0', 'duration': 2, 'failure': 0, 'depends': ['S1']}, {'name': 'S1', 'duration': 2, 'failure': 0, 'depends': ['S2']}, {'name': 'S2', 'duration': 2, 'failure': 0, 'depends': ['S3']}, {'name': 'S3', 'duration': 2, 'failure': 0, 'depends': ['S4']}, {'name': 'S4', 'duration': 2, 'failure': 0, 'depends': ['S5']}, {'name': 'S5', 'duration': 2, 'failure': 0, 'depends': ['S6']}, {'name': 'S6', 'duration': 2, 'failure': 0, 'depends': ['S7']}, {'name': 'S7', 'duration': 2, 'failure': 0, 'depends': ['S8']}, {'name': 'S8', 'duration': 2, 'failure': 0, 'depends': ['S9']}, {'name': 'S9', 'duration': 2, 'failure': 0, 'depends': ['S10']}, {'name': 'S10', 'duration': 2, 'failure': 0, 'depends': ['S0']}]})

