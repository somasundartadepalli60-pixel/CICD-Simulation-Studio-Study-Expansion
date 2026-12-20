"""Data-driven regression suite; original source identifiers are stored in the manifest."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio_shared.test_loader import register_cases
from engine import simulate
from engine import simulate, compare, validate, DEFAULT_STAGES
from engine import simulate, validate, compare
import unittest


def case_0000(self, _case_values):
    config = _case_values[0]
    result = simulate(config)
    self.assertTrue(all((x in ('passed', 'failed', 'skipped') for x in result['states'].values())))
    self.assertEqual(result['pipeline_passed'], all((v == 'passed' for v in result['states'].values())))
    self.assertTrue(all((0 <= n <= config['retries'] + 1 for n in result['attempts'].values())))
    self.assertLessEqual(result['worker_utilization'], 100)
    self.assertGreaterEqual(result['total_ticks'], result['pipeline_ticks'])
    for t in range(result['pipeline_ticks']):
        self.assertLessEqual(sum((a['start'] <= t < a['end'] for a in result['timeline'])), config['workers'])
    for attempt in result['timeline']:
        if attempt['stage'] != 'Build':
            self.assertTrue(any((a['stage'] == 'Build' and a['status'] == 'passed' and (a['end'] <= attempt['start']) for a in result['timeline'])))
    release = result['deployment']
    self.assertEqual(release['new_instances'] + release['old_instances'], config['instances'])
    if not result['pipeline_passed']:
        self.assertEqual(release['status'], 'not started')
    if result['pipeline_passed'] and config['health_failure'] == 100 and config['approval'] and config['rollback']:
        self.assertEqual(release['status'], 'rolled back')
        self.assertEqual(release['new_instances'], 0)


def case_0001(self, _case_values):
    r = simulate(_case_values[0])
    d = r['deployment']
    self.assertTrue(r['pipeline_passed'])
    self.assertEqual(d['status'], 'awaiting approval')
    self.assertEqual(d['new_instances'], 0)
    self.assertEqual(d['old_instances'], _case_values[1])
    self.assertEqual(d['events'], [])
    self.assertEqual(r['pipeline_ticks'], r['total_ticks'])


def case_0002(self, _case_values):
    r = simulate(_case_values[0])
    d = r['deployment']
    self.assertEqual(d['status'], 'deployed')
    self.assertEqual(d['new_instances'], _case_values[1])
    self.assertEqual(d['old_instances'], 0)
    self.assertEqual(len(d['events']), 1)
    self.assertEqual(d['events'][0]['batch'], _case_values[2])
    self.assertEqual(r['total_ticks'], 3)


def case_0003(self, _case_values):
    r = simulate(_case_values[0])
    d = r['deployment']
    self.assertEqual(d['status'], 'deployed')
    self.assertEqual(d['new_instances'], _case_values[1])
    self.assertEqual(d['old_instances'], 0)
    self.assertEqual([e['batch'] for e in d['events']], _case_values[2])
    self.assertEqual(r['total_ticks'], _case_values[3])


def case_0004(self, _case_values):
    r = simulate(_case_values[0])
    self.assertFalse(r['pipeline_passed'])
    self.assertEqual(r['states']['Stage0'], 'failed')
    self.assertEqual(list(r['states'].values()).count('skipped'), _case_values[1])
    self.assertEqual(sum(r['attempts'].values()), 1)
    self.assertEqual(r['pipeline_ticks'], 2)
    self.assertEqual(r['deployment']['status'], 'not started')


def case_0005(self, _case_values):
    r = simulate(_case_values[0])
    self.assertTrue(r['pipeline_passed'])
    self.assertEqual(r['pipeline_ticks'], _case_values[1])
    self.assertEqual(r['worker_utilization'], _case_values[2])
    self.assertEqual(len(r['timeline']), _case_values[3])
    self.assertEqual(r['retry_count'], 0)


def case_0006(self, _case_values):
    r = simulate(_case_values[0])
    self.assertFalse(r['pipeline_passed'])
    self.assertEqual(r['states']['Build'], 'failed')
    self.assertEqual(r['attempts']['Build'], _case_values[1])
    self.assertEqual(r['retry_count'], _case_values[2])
    self.assertEqual(r['pipeline_ticks'], _case_values[3])
    self.assertEqual(r['deployment']['status'], 'not started')


def case_0007(self, _case_values):
    r = simulate(_case_values[0])
    d = r['deployment']
    self.assertTrue(r['pipeline_passed'])
    self.assertEqual(d['status'], 'rolled back')
    self.assertEqual(d['new_instances'], 0)
    self.assertEqual(d['old_instances'], _case_values[1])
    self.assertEqual(len(d['events']), 2)
    self.assertFalse(d['events'][0]['healthy'])
    self.assertEqual(d['events'][-1]['action'], 'rollback to previous version')
    self.assertEqual(r['total_ticks'], 4)


def case_0008(self, _case_values):
    r = simulate(_case_values[0])
    d = r['deployment']
    self.assertTrue(r['pipeline_passed'])
    self.assertEqual(d['status'], 'deployed')
    self.assertEqual(d['new_instances'], _case_values[1])
    self.assertEqual(d['old_instances'], 0)
    self.assertEqual(len(d['events']), _case_values[2])
    self.assertTrue(all((e['batch'] == 1 for e in d['events'])))
    self.assertEqual(r['total_ticks'], _case_values[3])


def case_0009(self, _case_values):
    r = simulate(_case_values[0])
    self.assertTrue(r['pipeline_passed'])
    self.assertEqual(r['pipeline_ticks'], _case_values[1])
    self.assertEqual(r['worker_utilization'], 25.0)
    self.assertEqual(r['retry_count'], 0)
    self.assertTrue(all((s == 'passed' for s in r['states'].values())))
    self.assertEqual(r['deployment']['status'], 'awaiting approval')


def case_0010(self, _case_values):
    results = compare(_case_values[0])
    r = {item['name']: item['result'] for item in results}
    self.assertEqual(set(r), {'rolling', 'blue-green', 'canary'})
    for result in r.values():
        self.assertEqual(result['deployment']['status'], 'deployed')
        self.assertEqual(result['deployment']['new_instances'], _case_values[1])
    self.assertLessEqual(r['blue-green']['total_ticks'], r['rolling']['total_ticks'])
    self.assertLessEqual(r['canary']['total_ticks'], r['rolling']['total_ticks'])


def case_0011(self, _case_values):
    with self.assertRaises(ValueError):
        validate(_case_values[0])


def case_0012(self, _case_values):
    stages = [dict(name='A', duration=3), dict(name='B', duration=4)]
    self.assertEqual(simulate(dict(stages=stages, workers=2))['pipeline_ticks'], 4)
    self.assertEqual(simulate(dict(stages=stages, workers=1))['pipeline_ticks'], 7)


def case_0013(self, _case_values):
    stages = [dict(name='A', duration=1, failure=100), dict(name='B', duration=1, depends=['A'])]
    r = simulate(dict(stages=stages, retries=2))
    self.assertEqual(r['states'], {'A': 'failed', 'B': 'skipped'})
    self.assertEqual(r['attempts']['A'], 3)
    self.assertEqual(r['deployment']['status'], 'not started')


def case_0014(self, _case_values):
    r = simulate(dict(stages=[dict(name='A', duration=1)], health_failure=100))
    self.assertEqual(r['deployment']['status'], 'rolled back')
    self.assertEqual(r['deployment']['new_instances'], 0)


def case_0015(self, _case_values):
    r = simulate(dict(stages=[dict(name='A', duration=1)], approval=False))
    self.assertEqual(r['deployment']['status'], 'awaiting approval')


def case_0016(self, _case_values):
    for data in ({'workers': 0}, {'retries': True}, {'stages': []}, {'stages': [dict(name='A', duration=1, depends=['B'])]}, {'stages': [dict(name='A', duration=1, depends=['B']), dict(name='B', duration=1, depends=['A'])]}):
        with self.subTest(data=data), self.assertRaises(ValueError):
            validate(data)


def case_0017(self, _case_values):
    self.assertEqual(simulate({}), simulate({}))


def case_0018(self, _case_values):
    results = compare({'stages': [dict(name='A', duration=1)], 'health_failure': 0, 'instances': 6})
    self.assertEqual([r['result']['total_ticks'] for r in results], [7, 2, 3])


class ConsolidatedRegression(unittest.TestCase):
    """Original test cases, one independently reported result per scenario."""
    pass

register_cases(ConsolidatedRegression, globals(), Path(__file__).with_name("consolidated_cases.json"))
