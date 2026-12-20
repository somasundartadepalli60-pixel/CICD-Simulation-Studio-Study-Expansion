import unittest
import copy
from engine import simulate, validate, compare


class CICDRegression(unittest.TestCase):
    def test_timeline_0_42(self):
        cfg = {'retries': 0, 'seed': 42, 'stages': [{'name': 'Build', 'duration': 3, 'failure': 40, 'depends': []}, {'name': 'Tests', 'duration': 2, 'failure': 30, 'depends': ['Build']}, {'name': 'Scan', 'duration': 2, 'failure': 20, 'depends': ['Build']}]}
        r = simulate(cfg)
        durations = {s['name']: s['duration'] for s in cfg['stages']}
        for row in r['timeline']:
            self.assertEqual(row['end']-row['start'], durations[row['stage']])
        for name, attempts in r['attempts'].items():
            rows = [a for a in r['timeline'] if a['stage'] == name]
            self.assertEqual(len(rows), attempts)
            self.assertEqual([a['attempt'] for a in rows], list(range(1, attempts+1)))
        self.assertEqual(r['retry_count'], sum(max(0,n-1) for n in r['attempts'].values()))
        self.assertEqual([e['tick'] for e in r['events']], sorted(e['tick'] for e in r['events']))

