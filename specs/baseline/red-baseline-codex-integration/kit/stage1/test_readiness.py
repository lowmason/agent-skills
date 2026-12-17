"""Offline Stage 1 checks. Never call either participant client."""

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
        self.assertEqual(len(slots), 94)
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
        self.assertEqual(len(rows), 94)
        self.assertEqual({(r['status'], r.get('launch')) for r in rows}, {('UNRUN', 'BLOCKED')})
        self.assertIn('$0', status.getvalue())
