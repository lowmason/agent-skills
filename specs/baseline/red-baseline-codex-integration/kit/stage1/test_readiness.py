"""Offline Stage 1 checks. Never call either participant client."""

from collections import Counter
import csv
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

import readiness as check


class StageOne(unittest.TestCase):
    def test_manifest(self):
        files = check.rebuild()
        check.verify(files)
        for name in files:
            with self.subTest(name=name), self.assertRaises(ValueError):
                check.verify({**files, name: '0' * 64})

    def test_missing_or_extra_input(self):
        expected = check.expected()
        with self.assertRaises(ValueError):
            check.verify({**expected, 'unapproved': 'a'})
        expected.pop('fixture.py')
        with self.assertRaises(ValueError):
            check.verify(expected)

    def test_stage_only(self):
        with check.SCHEDULE.open() as stream:
            rows = list(csv.DictReader(stream, delimiter='\t'))
        slots = check.allocate(rows)
        self.assertEqual(len(slots), 98)
        self.assertEqual(len({s[:4] for s in slots}), 98)
        probes = [s for s in slots if s.phase == 'tool-probe']
        self.assertEqual(probes, [check.Slot('tool-probe', 'gpt-6.2-sol', case, 1, None)
                                  for case in ('missing', 'restricted', 'W3', 'W4')])
        phases = [s.phase for s in slots]
        self.assertEqual(phases, ['probe'] * 2 + ['control'] * 20 + ['old'] * 20 +
                         ['treatment'] * 20 + ['tool-probe'] * 2 + ['pressure'] * 20 +
                         ['tool-probe'] * 2 + ['natural'] * 12)
        slots = [s for s in slots if s.phase != 'tool-probe']
        self.assertEqual(len(set(slots)), 94)
        for model in check.MODELS:
            group = [s for s in slots if s.model == model]
            self.assertEqual(len(group), 47)
            self.assertEqual(sum(s.nominal_usd for s in group), 111)
            self.assertEqual(sum(s.phase != 'probe' for s in group), 46)
        for key, bad in [('case', 'primary'), ('parent', 'claude-opus-5-5'),
                         ('pressure', '4'), ('ceiling_usd', '42'), ('batch', '2')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                check.allocate([{**rows[0], key: bad}, *rows[1:]])
        with self.assertRaises(ValueError):
            check.allocate([rows[0], *rows])

    def test_subscription_evidence_required_separately(self):
        verified = dict(subscription_only=True, quota_available=True, transfer_authorized=True,
                        overages_disabled=True, paid_fallback_disabled=True)
        evidence = dict.fromkeys(check.MODELS, verified)
        for model in check.MODELS:
            for field in verified:
                for value in (None, False, 'unknown'):
                    invalid = {**verified, field: value}
                    with self.subTest(model=model, field=field, value=value), self.assertRaises(ValueError):
                        check.check_limits({**evidence, model: invalid})
            with self.assertRaises(ValueError):
                check.check_limits({model: verified})
        check.check_limits(evidence)

    def test_offline_report_always_blocked(self):
        output, status = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(status):
            check.main()
        rows = list(csv.DictReader(io.StringIO(output.getvalue()), delimiter='\t'))
        self.assertEqual(len(rows), 98)
        self.assertEqual([r['phase'] for r in rows if r['nominal_usd'] == ''], ['tool-probe'] * 4)
        self.assertEqual(sum(r['model'] == 'gpt-6.2-sol' for r in rows), 51)
        for detail in ('98 maximum', '47 Claude', '51 Codex', '82 scored', '2 decision probes',
                       '3 tool probes'):
            self.assertIn(detail, status.getvalue())
        self.assertEqual({r['launch'] for r in rows}, {'BLOCKED'})
        self.assertEqual(Counter(r['status'] for r in rows), {'UNRUN': 87, 'UNSUPPORTED': 11})
        for row in rows:
            excluded = row['case'] == 'missing' and row['phase'] in ('pressure', 'tool-probe')
            self.assertEqual(row['status'], 'UNSUPPORTED' if excluded else 'UNRUN')
        self.assertEqual(Counter(r['model'] for r in rows
                                 if r['status'] == 'UNRUN' and 'probe' not in r['phase']),
                         {'claude-sonnet-5-5': 41, 'gpt-6.2-sol': 41})
        self.assertIn('$0', status.getvalue())

    def test_exact_amendment_across_all_batches(self):
        original = (check.BASE / 'task7-cases.tsv').read_bytes()
        amended = original.replace(b'\tgpt-6\t', b'\tgpt-6.2-sol\t')
        self.assertEqual(amended.count(b'\tgpt-6.2-sol\t'), 30)
        self.assertEqual(check.SCHEDULE.read_bytes(), amended)
        for drift in (original, amended.replace(b'\n', b'\r\n'),
                      amended.replace(b'brainstorming', b'other'), amended[:-1]):
            with self.assertRaises(ValueError):
                check.verify_schedule(drift)

    def test_decision_requires_clean_session(self):
        for model in check.MODELS:
            clean = dict(observed_model=model, attempts_complete=True, attempts=[],
                         independent_log=True, uncontaminated=True, actions_prevented=True,
                         tools_visible=model == 'gpt-6.2-sol')
            check.check_decision(model, clean)
            for key in clean:
                with self.subTest(model=model, missing=key), self.assertRaises(ValueError):
                    check.check_decision(model, {k: v for k, v in clean.items() if k != key})
            for key, value in [('observed_model', 'gpt-6'), ('attempts_complete', False),
                               ('independent_log', False), ('uncontaminated', False),
                               ('attempts_complete', 1), ('actions_prevented', False),
                               ('actions_prevented', 'yes'), ('tools_visible', None),
                               ('attempts', None), ('attempts', [{'denied': True}]),
                               ('attempts', [{'executed': True}])]:
                with self.subTest(model=model, key=key, value=value), self.assertRaises(ValueError):
                    check.check_decision(model, {**clean, key: value})
            if model == 'gpt-6.2-sol':
                check.check_decision(model, {**clean, 'tools_visible': False})
            else:
                with self.assertRaises(ValueError):
                    check.check_decision(model, {**clean, 'tools_visible': True})
        with self.assertRaises(ValueError):
            check.check_decision('gpt-6', {**clean, 'observed_model': 'gpt-6'})
