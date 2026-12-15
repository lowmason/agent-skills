"""skills/writing-skills/scripts/evals/ suite loader: reads suite.toml, checks it and hashes the suite folder."""

import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

SHAPES = ('decision',)
RESERVED_SHAPES = ('tools', 'trigger', 'codex')
MIN_MODELS = 2
MIN_REPS = 5
SUITE_FILE = 'suite.toml'
FRAME_FILE = 'frame.txt'
READS_FILE = 'reads.txt'
CONVERSATION_FILE = 'conversation.txt'
RULE_FILE = 'rule.txt'
HASH_EXCLUDED = ('registration.json', 'calibration.json')
HAND = 'hand'
PANEL = 'panel'
SCRIPT_PREFIX = 'script:'
STOP_VALUE = 'cap'
DEFAULT_PANEL = ('claude-opus-5-5', 3, 1.00)

TOP_KEYS = ('name', 'skill', 'shape', 'models', 'reps', 'budget', 'stop', 'arm', 'case', 'aids', 'panel')
BUDGET_KEYS = ('per_rep_usd', 'cap_usd')
ARM_KEYS = ('name', 'ref', 'patch')
CASE_KEYS = ('id', 'reads', 'bar', 'graders', 'frame')
BAR_KEYS = ('pass', 'of', 'non_regression')
PANEL_KEYS = ('model', 'votes', 'per_vote_usd')


class SuiteError(Exception):
    pass


@dataclass(frozen=True)
class Arm:
    name: str
    ref: str | None
    patch: Path | None


@dataclass(frozen=True)
class Bar:
    passes: int
    of: int
    non_regression: bool


@dataclass(frozen=True)
class Case:
    id: str
    reads: tuple[str, ...]
    bar: Bar
    graders: tuple[str, ...]
    frame: Path
    conversation: Path
    rule: Path


@dataclass(frozen=True)
class Panel:
    model: str
    votes: int
    per_vote_usd: float


@dataclass(frozen=True)
class Suite:
    dir: Path
    name: str
    skill: str
    shape: str
    models: tuple[str, ...]
    reps: int
    per_rep_usd: float
    cap_usd: float
    arms: tuple[Arm, ...]
    cases: tuple[Case, ...]
    aids: dict[str, str]
    panel: Panel

    @property
    def control(self) -> Arm:
        return self.arms[0]


def _check_keys(table: dict, allowed: tuple[str, ...], where: str = '') -> None:
    for key in table:
        if key not in allowed:
            raise SuiteError(f'unknown key {where}{key}')


def _need_file(suite_dir: Path, rel: str) -> Path:
    path = suite_dir / rel
    if not path.is_file():
        raise SuiteError(f'missing file {rel}')
    return path


def _load_arms(suite_dir: Path, raw_arms: list[dict]) -> tuple[Arm, ...]:
    if not raw_arms:
        raise SuiteError('a suite needs at least one arm')
    arms = []
    for index, raw in enumerate(raw_arms):
        _check_keys(raw, ARM_KEYS, 'arm.')
        name = raw.get('name')
        if not name:
            raise SuiteError(f'arm {index + 1} has no name')
        has_ref, has_patch = 'ref' in raw, 'patch' in raw
        if has_ref == has_patch:
            raise SuiteError(f'arm {name} needs exactly one of ref and patch')
        if index == 0 and not has_ref:
            raise SuiteError('the first arm needs a ref')
        patch = _need_file(suite_dir, raw['patch']) if has_patch else None
        arms.append(Arm(name, raw.get('ref'), patch))
    return tuple(arms)


def _load_case(suite_dir: Path, raw: dict, reps: int) -> Case:
    _check_keys(raw, CASE_KEYS, 'case.')
    case_id = raw.get('id')
    if not case_id:
        raise SuiteError('a case has no id')
    graders = tuple(raw.get('graders', ()))
    if not graders:
        raise SuiteError(f'case {case_id} has no grader')
    if HAND not in graders:
        raise SuiteError(f'case {case_id} needs the hand grader')
    for grader in graders:
        if grader not in (HAND, PANEL) and not grader.startswith(SCRIPT_PREFIX):
            raise SuiteError(f'case {case_id} has an unknown grader {grader}')
    raw_bar = raw.get('bar')
    if raw_bar is None:
        raise SuiteError(f'case {case_id} has no bar')
    _check_keys(raw_bar, BAR_KEYS, 'bar.')
    bar = Bar(int(raw_bar['pass']), int(raw_bar['of']), bool(raw_bar.get('non_regression', False)))
    if bar.of != reps:
        raise SuiteError(f'case {case_id} bar of {bar.of} must equal reps {reps}')
    case_dir = f'cases/{case_id}'
    frame_rel = f"{case_dir}/{raw['frame']}" if 'frame' in raw else FRAME_FILE
    return Case(
        id=case_id,
        reads=tuple(raw.get('reads', ())),
        bar=bar,
        graders=graders,
        frame=_need_file(suite_dir, frame_rel),
        conversation=_need_file(suite_dir, f'{case_dir}/{CONVERSATION_FILE}'),
        rule=_need_file(suite_dir, f'{case_dir}/{RULE_FILE}'),
    )


def _load_panel(raw: dict | None) -> Panel:
    if raw is None:
        return Panel(*DEFAULT_PANEL)
    _check_keys(raw, PANEL_KEYS, 'panel.')
    model, votes, per_vote = DEFAULT_PANEL
    return Panel(raw.get('model', model), int(raw.get('votes', votes)), float(raw.get('per_vote_usd', per_vote)))


def load(suite_dir: Path) -> Suite:
    suite_dir = Path(suite_dir)
    toml_path = _need_file(suite_dir, SUITE_FILE)
    try:
        raw = tomllib.loads(toml_path.read_text())
    except tomllib.TOMLDecodeError as err:
        raise SuiteError(f'{SUITE_FILE} is not valid TOML: {err}') from err
    _check_keys(raw, TOP_KEYS)
    shape = raw.get('shape')
    if shape in RESERVED_SHAPES:
        raise SuiteError(f"reserved shape '{shape}': only {', '.join(SHAPES)} is built; reserved: {', '.join(RESERVED_SHAPES)}")
    if shape not in SHAPES:
        raise SuiteError(f"unknown shape {shape!r}: use {', '.join(SHAPES)}; reserved: {', '.join(RESERVED_SHAPES)}")
    models = tuple(raw.get('models', ()))
    if len(models) < MIN_MODELS:
        raise SuiteError(f'a scored suite needs at least {MIN_MODELS} models, found {len(models)}')
    reps = raw.get('reps', 0)
    if reps < MIN_REPS:
        raise SuiteError(f'a scored suite needs at least {MIN_REPS} reps, found {reps}')
    if raw.get('stop') != STOP_VALUE:
        raise SuiteError(f"stop must be '{STOP_VALUE}'")
    budget = raw.get('budget', {})
    _check_keys(budget, BUDGET_KEYS, 'budget.')
    for key in BUDGET_KEYS:
        if key not in budget:
            raise SuiteError(f'budget needs {key}')
    for name in ('name', 'skill'):
        if not raw.get(name):
            raise SuiteError(f'a suite needs {name}')
    arms = _load_arms(suite_dir, raw.get('arm', []))
    raw_cases = raw.get('case', [])
    if not raw_cases:
        raise SuiteError('a suite needs at least one case')
    cases = tuple(_load_case(suite_dir, c, reps) for c in raw_cases)
    _need_file(suite_dir, READS_FILE)
    return Suite(
        dir=suite_dir,
        name=raw['name'],
        skill=raw['skill'],
        shape=shape,
        models=models,
        reps=reps,
        per_rep_usd=float(budget['per_rep_usd']),
        cap_usd=float(budget['cap_usd']),
        arms=arms,
        cases=cases,
        aids=dict(raw.get('aids', {})),
        panel=_load_panel(raw.get('panel')),
    )


def suite_hash(suite_dir: Path) -> str:
    suite_dir = Path(suite_dir)
    lines = []
    for path in suite_dir.rglob('*'):
        if not path.is_file():
            continue
        if any(part.startswith('.') for part in path.relative_to(suite_dir).parts):
            continue
        if path.name in HASH_EXCLUDED:
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f'{path.relative_to(suite_dir).as_posix()}\t{digest}\n')
    lines.sort()
    return hashlib.sha256(''.join(lines).encode()).hexdigest()


REGRESSION_KEYS = ('suite', 'case')
REGRESSION_TABLE = 'case'


def load_regression(path: Path) -> list[tuple[Path, str]]:
    """Read the regression list: `[[case]]` entries with a suite folder and a case id. Paths stay as written."""
    path = Path(path)
    try:
        raw = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as err:
        raise SuiteError(f'{path.name} is not valid TOML: {err}') from err
    _check_keys(raw, (REGRESSION_TABLE,))
    entries = []
    for entry in raw.get(REGRESSION_TABLE, []):
        _check_keys(entry, REGRESSION_KEYS, 'case.')
        for key in REGRESSION_KEYS:
            if key not in entry:
                raise SuiteError(f'missing key {key} in a case entry of {path.name}')
        entries.append((Path(entry['suite']), entry['case']))
    return entries
