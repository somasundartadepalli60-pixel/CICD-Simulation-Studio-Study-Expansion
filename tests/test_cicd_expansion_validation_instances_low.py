import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_validation_instances_low(self):
        with self.assertRaises(ValueError):
            validate({'instances': 0})

