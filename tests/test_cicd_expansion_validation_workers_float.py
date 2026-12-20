import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_validation_workers_float(self):
        with self.assertRaises(ValueError):
            validate({'workers': 2.5})

