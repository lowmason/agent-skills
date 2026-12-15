# cc-guide: rules.settings rules.auto-memory lean.mcp @2.1.345
"""skills/writing-skills/scripts/evals/ runner: one isolated `claude -p` rep, and a batch of them.

Plan 123's recipe (specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates/sdd-kit/run_reps.sh), in Python:
- Each rep gets a new directory under /tmp: <run>/home is its HOME, <run>/home/tmp its TMPDIR and
  <run>/work, empty, its working directory. The runner refuses when <run>/work is inside a git repository.
  The rep's HOME holds only a link to ~/Library/Keychains, which the login needs, and only when that exists.
- The child gets only the variables child_env lists, and the flags of its shape (SHAPE_FLAGS).
- The raw stdout goes to the raw path the caller gives, outside the repository; stderr goes beside it as
  .err when it is not empty. The kept form is scrub.keep's. The run directory is always deleted.
- In a batch, the first rep runs alone and writes the prompt cache; the others then run together.

Claude Code flags and the child environment live in this file only, under the one citation line above.
probe.txt, beside this file, is plan 123's isolation probe prompt, byte for byte.
"""

import getpass
import json
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

import scrub

SYSTEM_PATH = '/usr/bin:/bin:/usr/sbin:/sbin'
SHAPE_FLAGS = {
    'decision': ['--tools', '', '--strict-mcp-config', '--setting-sources', '', '--disable-slash-commands',
                 '--no-session-persistence', '--output-format', 'json'],
}
SETTINGS = '{"syncClaudeAiSkills": false}'
RUN_PREFIX = 'evals-rep-'
RUN_PARENT = '/tmp'
CHILD_SHELL = '/bin/zsh'
DEFAULT_LANG = 'en_US.UTF-8'
ON = '1'
CLAUDE = 'claude'
KEYCHAINS = Path('Library') / 'Keychains'
COST_KEY = 'total_cost_usd'
RAW_NAME = 'rep{number}.json'
ERR_SUFFIX = '.err'


class RunnerError(Exception):
    pass


@dataclass
class Rep:
    number: int
    exit_status: int
    void: list[str]
    cost_usd: float
    kept: dict


def child_env(run_dir: Path) -> dict[str, str]:
    """The child's whole environment: nothing else from the caller's passes."""
    home = Path(run_dir) / 'home'
    user = os.environ.get('USER') or getpass.getuser()
    return {
        'HOME': str(home),
        'USER': user,
        'LOGNAME': os.environ.get('LOGNAME') or user,
        'PATH': SYSTEM_PATH,
        'SHELL': CHILD_SHELL,
        'TMPDIR': str(home / 'tmp'),
        'LANG': os.environ.get('LANG') or DEFAULT_LANG,
        'CLAUDE_CODE_DISABLE_ADVISOR_TOOL': ON,
        'CLAUDE_CODE_DISABLE_AUTO_MEMORY': ON,
    }


def command(claude: str, shape: str, model: str, budget_usd: float) -> list[str]:
    return [claude, '-p', '--model', model, *SHAPE_FLAGS[shape], '--max-budget-usd', f'{budget_usd:.2f}',
            '--settings', SETTINGS]


def _claude() -> str:
    found = shutil.which(CLAUDE)
    if found is None:
        raise RunnerError('refusing: no claude on PATH')
    return found


def _git_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}


def _inside_git(path: Path) -> bool:
    result = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=path, env=_git_env(),
                            capture_output=True, text=True)
    return result.returncode == 0


def _cost(raw_text: str) -> float:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return 0.0
    cost = data.get(COST_KEY) if isinstance(data, dict) else None
    return float(cost) if isinstance(cost, (int, float)) and not isinstance(cost, bool) else 0.0


def run_one(prompt: str, shape: str, model: str, budget_usd: float, raw_path: Path) -> Rep:
    """Run one rep in a new /tmp run directory and return it kept. Rep.number is 0; run_batch sets it."""
    raw_path = Path(raw_path)
    if raw_path.exists():
        raise RunnerError(f'refusing: {raw_path} exists')
    argv = command(_claude(), shape, model, budget_usd)
    run_dir = Path(tempfile.mkdtemp(prefix=RUN_PREFIX, dir=RUN_PARENT)).resolve()
    try:
        work = run_dir / 'work'
        (run_dir / 'home' / 'tmp').mkdir(parents=True)
        work.mkdir()
        keychains = Path.home() / KEYCHAINS
        if keychains.exists():
            (run_dir / 'home' / KEYCHAINS).parent.mkdir(parents=True)
            (run_dir / 'home' / KEYCHAINS).symlink_to(keychains)
        if _inside_git(work):
            raise RunnerError(f'refusing: {work} is inside a git repository')
        result = subprocess.run(argv, cwd=work, env=child_env(run_dir), input=prompt,
                                capture_output=True, text=True)
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        raw_path.write_text(result.stdout)
        if result.stderr:
            raw_path.with_suffix(ERR_SUFFIX).write_text(result.stderr)
        kept = scrub.keep(result.stdout, str(run_dir))
        return Rep(0, result.returncode, kept['void'], _cost(result.stdout), kept)
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


def run_batch(prompt: str, shape: str, model: str, budget_usd: float, numbers: list[int],
              raw_dir: Path) -> list[Rep]:
    """Run the first number alone, then the rest together. Raw files are raw_dir/rep<N>.json.

    When a rep raises, every other rep of the batch still finishes; the first error is raised with
    `finished`, the list of the reps that finished, in number order.
    """
    raw_dir = Path(raw_dir)
    for number in numbers:
        raw_path = raw_dir / RAW_NAME.format(number=number)
        if raw_path.exists():
            raise RunnerError(f'refusing: {raw_path} exists, so no rep ran')

    def one(number: int) -> Rep:
        rep = run_one(prompt, shape, model, budget_usd, raw_dir / RAW_NAME.format(number=number))
        return replace(rep, number=number)

    if not numbers:
        return []
    try:
        finished = [one(numbers[0])]
    except Exception as err:
        err.finished = []
        raise
    rest = numbers[1:]
    if not rest:
        return finished
    error = None
    with ThreadPoolExecutor(max_workers=len(rest)) as pool:
        for future in [pool.submit(one, number) for number in rest]:
            try:
                finished.append(future.result())
            except Exception as err:
                error = error or err
    if error is not None:
        error.finished = finished
        raise error
    return finished


def claude_version() -> str:
    result = subprocess.run([_claude(), '--version'], capture_output=True, text=True, check=True)
    return result.stdout.strip()
