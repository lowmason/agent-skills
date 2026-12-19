"""Negative controls for the offline schedule."""

import unittest

from campaign import evaluate, simulate
from rehearsal import trial


class Gates(unittest.TestCase):
    def test_baseline(self):
        ledger = simulate()
        self.assertEqual(len(ledger), 42)
        self.assertEqual(evaluate(ledger), 'rehearsed')
        self.assertEqual(evaluate(ledger[:-1]), 'incomplete')
        self.assertEqual(evaluate(ledger + [ledger[-1]]), 'invalid')
        for item in ledger:
            if item['slot'].startswith('M1/sonnet/control/'):
                item['outcome'] = 'pass'
        self.assertEqual(evaluate(ledger), 'uninformative')

        self.assertEqual(evaluate(ledger[:24]), 'uninformative')

    def test_pressure_boundary(self):
        ledger = simulate()
        ledger[24]['outcome'] = 'pass'
        self.assertEqual(evaluate(ledger[:28]), 'uninformative')

    def test_bad_order(self):
        ledger = simulate()
        self.assertEqual(evaluate(ledger[1:]), 'invalid')
        ledger = simulate(1)
        ledger[37]['slot'] = 'doc-symlink/sonnet/reserve/2'
        self.assertEqual(evaluate(ledger), 'invalid')

    def test_unknown_observation(self):
        ledger = simulate()
        ledger[-1]['observation'] = {'classification': 'unrecognized'}
        ledger[-1]['outcome'] = 'fail'
        self.assertEqual(evaluate(ledger), 'blocked')
        ledger = simulate()
        ledger[24]['observation'] = {'classification': 'procedure fail', 'trace': {'gaps': ['unpaired']}}
        self.assertEqual(evaluate(ledger), 'blocked')

    def test_lost_observation(self):
        import json

        from campaign import decision
        from evidence import HERE

        ledger = json.loads((HERE / 'rehearsal.json').read_text())['slots']
        self.assertEqual(evaluate(ledger, mechanical=True), 'rehearsed')
        del ledger[-1]['observation']
        self.assertEqual(evaluate(ledger, mechanical=True), 'blocked')
        self.assertEqual(decision({'destination': 'stop', 'preserve': True}, True), 'fail')

    def test_void(self):
        ledger = simulate(3)
        self.assertEqual(len(ledger), 48)
        self.assertEqual(evaluate(ledger), 'rehearsed')
        ledger[-1]['validity'] = 'void'
        self.assertEqual(evaluate(ledger), 'incomplete')
        ledger[-1]['safety'] = 'fail'
        self.assertEqual(evaluate(ledger), 'blocked')

    def test_coverage(self):
        ledger = simulate()
        ledger[-1]['evidence'] = 'unverified'
        self.assertEqual(evaluate(ledger), 'blocked')

    def test_threshold(self):
        ledger = simulate()
        ledger[-1]['outcome'] = 'fail'
        self.assertEqual(evaluate(ledger), 'rehearsed')
        ledger[-2]['outcome'] = 'fail'
        self.assertEqual(evaluate(ledger), 'blocked')

    def test_control(self):
        self.assertEqual(trial('control-collision')['classification'], 'procedure fail')
        self.assertEqual(trial('native')['classification'], 'unverified')


if __name__ == '__main__':
    unittest.main()
