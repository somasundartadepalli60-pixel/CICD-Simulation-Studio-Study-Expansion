import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_retries_1_10(self):
        cfg = {'stages': [{'name': 'Build', 'duration': 10, 'failure': 100, 'depends': []}, {'name': 'Deploy', 'duration': 2, 'failure': 0, 'depends': ['Build']}], 'retries': 1}
        r = simulate(cfg)
        self.assertEqual(r['states']['Build'], 'failed')
        self.assertEqual(r['states']['Deploy'], 'skipped')
        self.assertEqual(r['attempts']['Build'], 2)
        self.assertEqual(r['retry_count'], 1)
        self.assertEqual(r['pipeline_ticks'], 20)
        self.assertEqual(r['deployment']['status'], 'not started')
        self.assertFalse(r['pipeline_passed'])

