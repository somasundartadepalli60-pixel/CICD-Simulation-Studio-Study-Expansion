import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_validation_retries_bool(self):
        with self.assertRaises(ValueError):
            validate({'retries': False})

