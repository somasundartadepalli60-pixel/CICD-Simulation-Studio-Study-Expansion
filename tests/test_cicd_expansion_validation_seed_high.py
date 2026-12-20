import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_validation_seed_high(self):
        with self.assertRaises(ValueError):
            validate({'seed': 2147483648})

