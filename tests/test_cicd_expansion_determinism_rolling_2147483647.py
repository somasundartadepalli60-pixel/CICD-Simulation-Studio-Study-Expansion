import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_determinism_rolling_2147483647(self):
        cfg = {'strategy': 'rolling', 'seed': 2147483647, 'workers': 4, 'retries': 3, 'health_failure': 25}
        r = simulate(cfg)
        self.assertEqual(r, simulate(cfg))
        self.assertGreaterEqual(r['total_ticks'], r['pipeline_ticks'])
        self.assertLessEqual(r['worker_utilization'], 100)
        self.assertTrue(all(v in ('passed', 'failed', 'skipped') for v in r['states'].values()))

