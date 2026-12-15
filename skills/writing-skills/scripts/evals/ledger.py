"""skills/writing-skills/scripts/evals/ spend ledger: one file for each suite in scratch; every `claude` call counts against its cap."""

import json
import os
from datetime import datetime
from pathlib import Path

SCRATCH_ENV = 'EVALS_SCRATCH_ROOT'
DEFAULT_SCRATCH = Path.home() / '.cache' / 'agent-skills' / 'scratch' / 'evals'
LEDGER_FILE = 'ledger.json'


class SpendCap(Exception):
    pass


def scratch_root() -> Path:
    override = os.environ.get(SCRATCH_ENV)
    return Path(override) if override else DEFAULT_SCRATCH


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec='seconds')


class Ledger:
    def __init__(self, suite_name: str, cap_usd: float):
        self.path = scratch_root() / suite_name / LEDGER_FILE
        self.cap_usd = cap_usd
        self.entries: list[dict] = []
        if self.path.exists():
            data = json.loads(self.path.read_text())
            self.entries = data['entries']
            old = data['cap_usd']
            if old != cap_usd:
                self._append(f'cap {old} -> {cap_usd}', 0)

    def spent(self) -> float:
        return sum(entry['cost_usd'] for entry in self.entries)

    def check(self, worst_case_usd: float, command: str) -> None:
        spent = self.spent()
        if spent + worst_case_usd > self.cap_usd:
            raise SpendCap(f'spent ${spent:.2f} + next batch ${worst_case_usd:.2f} > cap ${self.cap_usd:.2f}')

    def add(self, command: str, cost_usd: float) -> None:
        self._append(command, cost_usd)

    def _append(self, command: str, cost_usd: float) -> None:
        self.entries.append({'command': command, 'when': _now(), 'cost_usd': cost_usd})
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({'cap_usd': self.cap_usd, 'entries': self.entries}, indent=2) + '\n')
