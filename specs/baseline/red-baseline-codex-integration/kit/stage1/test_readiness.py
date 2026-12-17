"""Offline Stage 1 checks. Never call either participant client."""

import csv
import unittest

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
            self.assertEqual(sum(s.maximum for s in group), 111)
            self.assertEqual(sum(s.phase != 'probe' for s in group), 46)
        for key, bad in [('case', 'primary'), ('parent', 'claude-opus-5-5'),
                         ('pressure', '4'), ('ceiling_usd', '42'), ('batch', '2')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                check.allocate([{**rows[0], key: bad}, *rows[1:]])
        with self.assertRaises(ValueError):
            check.allocate([rows[0], *rows])

    def test_invalid_funding(self):
        with check.SCHEDULE.open() as stream:
            slots = check.allocate(list(csv.DictReader(stream, delimiter='\t')))
        for funds, total in [(0, 0), (110, 222), (111, 221)]:
            with self.assertRaises(ValueError):
                check.check_limits(slots, funds, total)
        check.check_limits(slots, 111, 222)
