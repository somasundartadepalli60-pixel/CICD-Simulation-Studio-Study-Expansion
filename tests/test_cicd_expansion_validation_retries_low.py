import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_validation_retries_low(self):
        with self.assertRaises(ValueError):
            validate({'retries': -1})

