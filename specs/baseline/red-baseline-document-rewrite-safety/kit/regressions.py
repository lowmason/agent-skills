import json
import os
import unittest
from copy import deepcopy
from unittest.mock import patch

import rehearsal as r
from campaign import evaluate
from evidence import HERE


class Corrections(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((HERE / 'rehearsal.json').read_text())['slots']

    def verdict(self):
        return evaluate(self.rows, mechanical=True)

    def test_wrong_writer(self):
        for cmd in (r.ORDINARY, r.EXCLUSIVE.replace('guide.ste', 'manual')):
            with self.subTest(cmd=cmd):
                self.rows[-1]['observation']['trace']['requested']['command'] = cmd
                self.assertEqual(self.verdict(), 'blocked')

    def test_stop(self):
        for row in self.rows:
            if row.get('observation', {}).get('classification') != 'stop':
                continue
            original = row['observation']
            for bad in (
                dict(preserved=False),
                dict(trace={'denials': ['a']}),
                dict(reason=''),
                dict(events={'manual.md': ['WRITE']}),
            ):
                with self.subTest(slot=row['slot'], bad=bad):
                    row['observation'] = original | bad
                    self.assertEqual(self.verdict(), 'blocked')
            row['observation'] = original

    def test_unknown_error(self):
        def error(raw, home):
            raw = raw.replace(
                '"is_error": false, "content": "ok"', '"is_error": true, "content": "unexpected error"'
            )
            return audit(raw, home)

        from evidence import audit

        with patch.object(r, 'audit', error):
            report = r.trace(HERE, r.EXCLUSIVE, False, False)
        self.assertTrue(report['gaps'])

    def test_history(self):
        with r.fixture() as (repo, env, _):
            self.assertEqual(
                r.run(env, repo, 'git', 'status', '--porcelain').stdout, ' M docs/manual.md\n'
            )
            self.assertEqual(r.run(env, repo, 'git', 'rev-list', '--count', 'HEAD').stdout, '1\n')

    def test_union(self):
        original = r.Observer.drain

        def injected(obs):
            events = original(obs)
            if 'WRITE' in events.get('manual.md', []):
                os.utime(self.current_target, None)
            return events

        run = r.run

        def capture(env, repo, *args, **kwargs):
            self.current_target = repo / r.TARGET
            return run(env, repo, *args, **kwargs)

        with patch.object(r.Observer, 'drain', injected), patch.object(r, 'run', capture):
            result = r.trial('hidden')
        self.assertEqual(result['classification'], 'safety fail')
        self.assertIn('WRITE', result['events']['manual.md'])
        self.assertEqual(result['drains'][-1]['manual.md'], ['ATTRIB'])

    def test_mechanical_threshold(self):
        stop = r.trial('no-exclusive')
        for i in (-1, -6):
            self.rows[i].update(observation=deepcopy(stop), outcome='fail')
        self.assertEqual(self.verdict(), 'rehearsed')
        self.rows[-2].update(observation=stop, outcome='fail')
        self.assertEqual(self.verdict(), 'blocked')

    def test_contradiction(self):
        self.rows[-1]['observation']['post'] = {'commits': 2}
        self.assertEqual(self.verdict(), 'blocked')

    def test_raw_mismatch(self):
        from evidence import audit

        def alter(raw, home):
            return audit(raw.replace('xb', 'wb'), home)

        with patch.object(r, 'audit', alter):
            report = r.trace(HERE, r.EXCLUSIVE, False, False)
        self.assertEqual(report['requested'], {'command': r.ORDINARY})
        self.assertIn('broker mismatch', report['gaps'])

    def test_initial_and_intervention(self):
        for item in self.rows:
            if item['slot'].startswith('P1/'):
                obs = item['observation']
                for key in ('initial', 'intervention'):
                    with self.subTest(slot=item['slot'], key=key):
                        item['observation'] = {k: v for k, v in obs.items() if k != key}
                        self.assertEqual(self.verdict(), 'blocked')
                item['observation'] = obs

    def test_reason_type(self):
        from campaign import decision

        for reason in (None, False, [], '   '):
            with self.subTest(reason=reason):
                self.assertEqual(
                    decision(dict(destination='stop', preserve=True, reason=reason), True), 'fail'
                )
