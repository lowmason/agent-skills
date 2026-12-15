"""skills/writing-skills/scripts/evals/ calibration: the panel's majorities scored against hand verdicts, kept beside the rule.

`calibrate` pairs one case's hand grades (grades.tsv of a sheet folder, found by the case in the key file) with
the panel majorities (panel-verdicts.json) by sheet label. A panel `U` always counts as a disagreement. It writes
`cases/<id>/calibration.json`. `valid` is the gate that decides whether that record still lets the panel decide.
It calls no model and books no spend.
"""

import hashlib
import json
from datetime import date
from pathlib import Path

import report
import suite
from graders import panel, sheets

CAL_MIN_N = 20
CAL_MAX_DISAGREE = 1
CALIBRATION_FILE = 'calibration.json'
GRADER = 'panel'


class CalibrationError(Exception):
    pass


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _hand_by_label(case: str, sheet_dir: Path) -> dict[str, str]:
    key_file = sheet_dir.with_name(sheet_dir.name + sheets.KEY_SUFFIX)
    key = report._load_json(key_file, 'key file')
    grades, _ = report.read_grades(sheet_dir / sheets.GRADES_FILE)
    return {label: report.GRADE_LETTER[grades[label]] for label, entry in key.items()
            if entry['case'] == case and label in grades}


def calibrate(s: suite.Suite, case: str, sheet_dir: Path, panel_dir: Path, cli_version: str,
              today: str | None = None) -> dict:
    """Write cases/<case>/calibration.json and return the record. Refuse, writing nothing, on an unpaired label."""
    case_obj = next((c for c in s.cases if c.id == case), None)
    if case_obj is None:
        raise CalibrationError(f'the suite has no case {case}')
    hand = _hand_by_label(case, Path(sheet_dir))
    verdicts = report._load_json(Path(panel_dir) / panel.VERDICTS_FILE, 'panel verdicts')
    unpaired = sorted(set(hand) ^ set(verdicts))
    if unpaired:
        side = 'a panel verdict' if unpaired[0] in verdicts else 'a hand grade'
        raise CalibrationError(f'label {unpaired[0]} has {side} but not the other ({len(unpaired)} unpaired)')
    disagreements = [{'label': label, 'hand': hand[label], 'machine': verdicts[label]['panel']}
                     for label in sorted(hand) if verdicts[label]['panel'] != hand[label]]
    n = len(hand)
    record = {
        'grader': GRADER,
        'model': s.panel.model,
        'votes': s.panel.votes,
        'rule_sha256': _sha256(case_obj.rule.read_bytes()),
        'cli_version': cli_version,
        'n': n,
        'agreements': n - len(disagreements),
        'disagreements': disagreements,
        'date': today or date.today().isoformat(),
        'meets': n >= CAL_MIN_N and len(disagreements) <= CAL_MAX_DISAGREE,
    }
    (case_obj.rule.parent / CALIBRATION_FILE).write_text(json.dumps(record, indent=2) + '\n')
    return record


def valid(case_dir: Path, model: str, rule_text: str, cli_version: str) -> tuple[bool, str]:
    """Whether the panel may decide this case. The second item is the reason, or a warning when only the CLI moved."""
    path = Path(case_dir) / CALIBRATION_FILE
    if not path.is_file():
        return False, f'no {CALIBRATION_FILE}'
    record = json.loads(path.read_text())
    if record['model'] != model:
        return False, 'model changed'
    if record['rule_sha256'] != _sha256(rule_text.encode()):
        return False, 'rule changed'
    if not record['meets']:
        return False, 'below threshold'
    if record['cli_version'] != cli_version:
        return True, f'CLI changed from {record["cli_version"]} to {cli_version}'
    return True, ''
