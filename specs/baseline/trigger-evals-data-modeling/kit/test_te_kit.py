'''Self-tests for plan 118's trigger-eval kit, on a stub claude and on synthetic records. No test runs a model.

The runner tests start a stub claude (a bash script given as CLAUDE_BIN) with every root, scratch, fixture and
repository path moved into the test's temporary folder (the TE_* variables). The runner starts the stub under
`env -i`, so every path the stub needs is written into its text. The audit, tally, query and split tests call
the kit's Python in-process, on synthetic records. Sources: plan 111's kit tests
(specs/baseline/red-baseline-codes-description/kit/test_cd_kit.py), cut to this kit's names, with the tests
that plan 118's Task 11 adds: the query suite and its split, the target of each query as the skill under test,
the owner's 2026-11-28 ruling on a load before the first void event, and the tally by skill, split and model.
'''
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

import audit
import cases
import queries
import rep_tools
import split
import triggers

KIT = Path(__file__).resolve().parent
REPO_ROOT = KIT.parents[3]
RECORD = KIT.parents[1] / 'trigger-evals-data-modeling.md'
PLAN111_KIT = KIT.parents[1] / 'red-baseline-codes-description' / 'kit'
RUN_TRIGGERS = KIT / 'run_trigger_reps.sh'
SONNET, OPUS = 'claude-sonnet-5-5', 'claude-opus-5-5'
FIELD = 'credential_expires_at'
TRIGGER_TOOLS = 'Read,Glob,Grep,Skill'
CROSS_SESSION_TOOLS = ('ListAgents', 'SendMessage', 'PushNotification', 'RemoteTrigger')
SHELL_ADDED = {'PWD', 'SHLVL', '_', 'OLDPWD'}
KEEP = ('HOME', 'USER', 'LOGNAME', 'PATH', 'SHELL', 'TMPDIR', 'LANG')
DISABLE = ('CLAUDE_CODE_DISABLE_ADVISOR_TOOL', 'CLAUDE_CODE_DISABLE_AUTO_MEMORY')
REP_ENV = set(KEEP) | set(DISABLE)
LISTED = ('explore-data', 'validate-data', 'develop-testing-strategy', 'recommend-probabilistic-model',
          'bayesian-workflow', 'recommend-causal-design', 'track-model-experiments', 'tune-hyperparameters')
TREP_DIR = '/private/tmp/te118/rep1'
PLAN = 'specs/plans/118-portability-lints-and-skill-checks.md'
QID = 'explore-data-L01'
NEAR = 'explore-data-N01'
TARGET = 'explore-data'
SIBLING = 'validate-data'


def run(cmd: list[str], env: dict | None = None, cwd: Path = KIT, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, env=env, cwd=cwd, capture_output=True, text=True, check=False, timeout=timeout)


def kit_tool(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return run(['uv', 'run', '--no-project', '-q', 'python', *args], env=env)


# --- run_trigger_reps.sh, on a stub claude ----------------------------------------------------------------------

STUB = r'''#!/bin/bash
log='@DIR@/calls.log'
printf '%s\n' "$*" >> "$log"
n=$(wc -l < "$log" | tr -d ' ')
cat > '@DIR@'/stdin.$n
printf '%s\n' "$@" > '@DIR@'/args.$n
env > '@DIR@'/env.$n
if [ -f '@DIR@'/actions.sh ]; then . '@DIR@'/actions.sh; fi
printf '{"type":"system","subtype":"init","cwd":"%s","tools":["Read","Glob","Grep","Skill"],' "$PWD"
printf '"skills":["bayesian-workflow","develop-testing-strategy","explore-data","recommend-causal-design",'
printf '"recommend-probabilistic-model","track-model-experiments","tune-hyperparameters","validate-data",'
printf '"writing-plans"],"model":"claude-sonnet-5-5","credential_expires_at":1790000000}\n'
printf '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"s1","name":"Skill",'
printf '"input":{"skill":"explore-data"}}]}}\n'
printf '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"s1","content":"Launching"}]}}\n'
if [ -f '@DIR@'/extra_lines ]; then cat '@DIR@'/extra_lines; fi
if [ -f '@DIR@'/result_line ]; then cat '@DIR@'/result_line; else
printf '{"type":"result","subtype":"success","is_error":false,"result":"Done.","num_turns":2,"result_index":0,'
printf '"total_cost_usd":0.01,"credential_expires_at":1790000000,'
printf '"modelUsage":{"claude-sonnet-5-5":{"costUSD":0.01,"credential_expires_at":1790000000}}}\n'
fi
'''


class TriggerKit:
    '''One test's temporary world for the trigger runner: a source repository with skills/, the fixture, a stub.'''

    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.real = tmp / 'real'
        (self.real / 'Library' / 'Keychains').mkdir(parents=True)
        self.troot = tmp / 'troot'
        self.tscratch = tmp / 'tscratch'
        self.fixtures = tmp / 'fixtures'
        trigger = self.fixtures / 'trigger'
        (trigger / 'repo').mkdir(parents=True)
        (trigger / 'repo' / 'README.md').write_text('A fixture project.\n')
        (trigger / 'listing.txt').write_text((KIT / 'fixtures' / 'trigger' / 'listing.txt').read_text())
        self.repo = tmp / 'srcrepo'
        for name in LISTED + ('writing-plans',):
            (self.repo / 'skills' / name).mkdir(parents=True)
            (self.repo / 'skills' / name / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Use when {name}\n---\n')
        (self.repo / 'specs').mkdir()
        (self.repo / 'specs' / 'plan.md').write_text('the plan, which no rep may read\n')
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        self.commit('start')
        self.sha = self.head()
        self.stub_dir = tmp / 'stub'
        self.stub_dir.mkdir()
        self.stub = self.stub_dir / 'claude'
        self.stub.write_text(STUB.replace('@DIR@', str(self.stub_dir)))
        self.stub.chmod(0o755)

    def commit(self, message: str) -> None:
        git = ['git', '-C', str(self.repo), '-c', 'user.name=t', '-c', 'user.email=t@example.invalid',
               '-c', 'commit.gpgsign=false']
        subprocess.run(git + ['add', '-A'], check=True)
        subprocess.run(git + ['commit', '-q', '-m', message], check=True)

    def head(self) -> str:
        return subprocess.run(['git', '-C', str(self.repo), 'rev-parse', 'HEAD'], capture_output=True, text=True
                              ).stdout.strip()

    def env(self) -> dict:
        user = os.environ.get('USER') or 'tester'
        return {'HOME': str(self.real), 'USER': user, 'LOGNAME': user, 'PATH': os.environ['PATH'],
                'SHELL': '/bin/bash', 'LANG': 'C', 'TE_TROOT': str(self.troot),
                'TE_TRIGGER_SCRATCH': str(self.tscratch), 'TE_FIXTURES': str(self.fixtures),
                'TE_REPO': str(self.repo), 'CLAUDE_BIN': str(self.stub)}

    def out(self, prompt: str = QID, arm: str = 'new', model: str = SONNET) -> Path:
        return self.tmp / 'out' / prompt / arm / model

    def run(self, prompt: str = QID, arm: str = 'new', first: int | str = 1, last: int | str = 1, model: str = SONNET,
            ref: str | None = None, out: Path | None = None, env: dict | None = None, extra: tuple = ()
            ) -> subprocess.CompletedProcess:
        out = out or self.out(prompt, arm, model)
        return run(['/bin/bash', str(RUN_TRIGGERS), ref or self.sha, arm, prompt, str(out), str(first), str(last),
                    model, *extra], env=env or self.env(), cwd=self.tmp)

    def actions(self, text: str) -> None:
        (self.stub_dir / 'actions.sh').write_text(text)

    def calls(self) -> list[str]:
        log = self.stub_dir / 'calls.log'
        return log.read_text().splitlines() if log.exists() else []

    def args(self, n: int = 1) -> list[str]:
        return (self.stub_dir / f'args.{n}').read_text().splitlines()

    def rep_env(self, n: int = 1) -> dict:
        text = (self.stub_dir / f'env.{n}').read_text()
        return dict(line.split('=', 1) for line in text.splitlines() if '=' in line)

    def summary_path(self, rep: int = 1, prompt: str = QID, arm: str = 'new', model: str = SONNET) -> Path:
        return self.out(prompt, arm, model) / f'rep{rep}' / 'summary.json'

    def summary(self, rep: int = 1, prompt: str = QID, arm: str = 'new', model: str = SONNET) -> dict:
        return json.loads(self.summary_path(rep, prompt, arm, model).read_text())

    def stream(self, rep: int = 1, prompt: str = QID, arm: str = 'new', model: str = SONNET) -> Path:
        return self.tscratch / prompt / arm / model / f'rep{rep}.jsonl'

    def void_reasons(self, rep: int = 1, prompt: str = QID, arm: str = 'new', model: str = SONNET) -> list[str]:
        # The trig fixture points TE_TRIGGER_SCRATCH at self.tscratch for the in-process audit.
        return audit.void_reasons(self.summary_path(rep, prompt, arm, model).parent)


@pytest.fixture
def trig(tmp_path: Path, monkeypatch) -> TriggerKit:
    monkeypatch.setenv('TE_TRIGGER_SCRATCH', str(tmp_path / 'tscratch'))
    return TriggerKit(tmp_path)


def trigger_ok(trig: TriggerKit, **kwargs) -> subprocess.CompletedProcess:
    done = trig.run(**kwargs)
    assert done.returncode == 0, done.stdout + done.stderr
    return done


def snapshot_home(trig: TriggerKit) -> None:
    trig.actions(f'cp "$HOME/.claude/settings.json" \'{trig.tmp}/settings.json\'\n'
                 f'ls "$HOME/.claude/skills" > \'{trig.tmp}/skills.txt\'\n'
                 f'ls -A > \'{trig.tmp}/repo.txt\'\n')


def test_each_rep_is_one_claude_call_in_a_new_folder_with_its_own_home_and_scratch(trig):
    # Rule 1 and rule 2's single claude -p call per rep: rep 2 starts in a new folder, with a new HOME and TMPDIR,
    # and sees nothing that rep 1 left there.
    # The stub sets $n, its call number, before it sources the actions.
    trig.actions(f'ls -A "$HOME" "$TMPDIR" > \'{trig.tmp}\'/listing.$n\n'
                 'touch "$HOME/left-by-a-rep" "$TMPDIR/left-by-a-rep"\n')
    trigger_ok(trig, first=1, last=2)
    assert len(trig.calls()) == 2
    homes = [trig.rep_env(n)['HOME'] for n in (1, 2)]
    tmps = [trig.rep_env(n)['TMPDIR'] for n in (1, 2)]
    assert homes == [f'{os.path.realpath(trig.troot)}/rep{n}/home' for n in (1, 2)]
    assert tmps == [f'{os.path.realpath(trig.troot)}/rep{n}/tmp' for n in (1, 2)]
    assert 'left-by-a-rep' not in (trig.tmp / 'listing.2').read_text()
    assert os.listdir(trig.troot) == []


def test_runner_refuses_a_rep_root_inside_a_git_repository(trig):
    env = {**trig.env(), 'TE_TROOT': str(trig.repo / 'troot')}
    done = trig.run(env=env)
    assert done.returncode == 2 and 'inside a git repository' in done.stdout + done.stderr
    assert trig.calls() == []


def test_rep_settings_deny_bash_and_home_reads_and_block_reads_outside_the_working_directory(trig):
    snapshot_home(trig)
    trigger_ok(trig)
    settings = json.loads((trig.tmp / 'settings.json').read_text())
    deny = settings['permissions']['deny']
    assert 'Bash' in deny and 'Read(~/**)' in deny
    assert set(CROSS_SESSION_TOOLS) <= set(deny)
    assert settings['permissions']['blockReadsOutsideWorkingDirectories'] is True
    assert settings['syncClaudeAiSkills'] is False
    assert settings['skillListingBudgetFraction'] == 0.05
    assert 'skillListingMaxDescChars' not in settings


def test_runner_flags_and_env(trig):
    trigger_ok(trig, model=OPUS)
    args = trig.args()
    assert args[args.index('--tools') + 1] == TRIGGER_TOOLS
    assert args[args.index('--allowedTools') + 1] == TRIGGER_TOOLS
    assert args[args.index('--setting-sources') + 1] == 'user'
    assert args[args.index('--max-turns') + 1] == '3'
    assert args[args.index('--max-budget-usd') + 1] == '0.25'
    assert args[args.index('--output-format') + 1] == 'stream-json'
    assert args[args.index('--model') + 1] == OPUS
    for flag in ('--strict-mcp-config', '--no-session-persistence', '--verbose', '-p'):
        assert flag in args
    # The listing is what the test reads, so neither flag may hide it.
    assert '--disable-slash-commands' not in args and '--settings' not in args
    env = trig.rep_env()
    assert set(env) - SHELL_ADDED <= REP_ENV
    assert env['CLAUDE_CODE_DISABLE_AUTO_MEMORY'] == '1' and env['PATH'] == '/usr/bin:/bin:/usr/sbin:/sbin'


@pytest.mark.parametrize('qid', [QID, NEAR, 'tune-hyperparameters-L12', 'recommend-causal-design-N08'])
def test_runner_sends_the_query_text_of_the_id_it_was_given(trig, qid):
    trigger_ok(trig, prompt=qid)
    assert (trig.stub_dir / 'stdin.1').read_text() == queries.QUERY_IDS[qid].text + '\n'
    assert trig.summary(prompt=qid)['prompt'] == qid


def test_rep_home_lists_the_refs_skills_and_nothing_else_of_the_repository(trig):
    snapshot_home(trig)
    trigger_ok(trig)
    assert (trig.tmp / 'skills.txt').read_text().split() == sorted(LISTED + ('writing-plans',))
    assert sorted((trig.tmp / 'repo.txt').read_text().split()) == ['.git', 'README.md']


def test_runner_places_the_ref_it_was_given(trig):
    trig.actions(f'cat "$HOME/.claude/skills/validate-data/SKILL.md" > \'{trig.tmp}/vd.txt\'\n')
    (trig.repo / 'skills' / 'validate-data' / 'SKILL.md').write_text('---\nname: validate-data\ndescription: changed\n---\n')
    trig.commit('second')
    trigger_ok(trig)
    assert 'changed' not in (trig.tmp / 'vd.txt').read_text()


@pytest.mark.parametrize('name', LISTED)
def test_runner_refuses_a_ref_whose_skills_lack_a_listed_skill(trig, name):
    subprocess.run(['git', '-C', str(trig.repo), 'rm', '-rq', f'skills/{name}'], check=True)
    trig.commit(f'drop {name}')
    done = trig.run(ref='HEAD')
    assert done.returncode == 2 and f'skills/{name}' in done.stdout + done.stderr
    assert trig.calls() == []
    assert trig.run(ref=trig.sha).returncode == 0


@pytest.mark.parametrize('what', ['arm', 'old', 'prompt', 'plan111', 'model', 'out', 'ref', 'first', 'order'])
def test_runner_refuses_bad_arguments(trig, what):
    kwargs = {'arm': {'arm': 'control'}, 'old': {'arm': 'old'}, 'prompt': {'prompt': 'explore-data-L13'},
              'plan111': {'prompt': 'P1'}, 'model': {'model': 'claude-haiku-5-5'},
              'ref': {'ref': 'no-such-ref'}, 'first': {'first': 'x'}, 'order': {'first': 2, 'last': 1},
              'out': {'out': trig.tmp / 'out' / QID / 'pilot' / SONNET}}[what]
    # Each refusal names its own reason, so a later check that also stops the run cannot stand in for it.
    reason = {'arm': 'arm control is not new or pilot', 'old': 'arm old is not new or pilot',
              'prompt': 'explore-data-L13 is not a query id', 'plan111': 'P1 is not a query id',
              'model': 'model claude-haiku-5-5 is not', 'ref': 'no-such-ref names no commit',
              'first': 'first and last must be positive integers', 'order': 'need 1 <= first <= last',
              'out': f'does not end in {QID}/new/{SONNET}'}[what]
    done = trig.run(**kwargs)
    assert done.returncode == 2, done.stdout + done.stderr
    assert reason in done.stdout + done.stderr
    assert trig.calls() == []


def test_runner_refuses_a_non_empty_root(trig):
    trig.troot.mkdir()
    (trig.troot / 'stray').write_text('x\n')
    done = trig.run()
    assert done.returncode == 3 and 'not empty' in done.stdout + done.stderr
    assert trig.calls() == []


def test_runner_refuses_a_rep_that_exists_in_the_out_folder_or_in_scratch(trig):
    trigger_ok(trig)
    done = trig.run()
    assert done.returncode == 2 and 'exists' in done.stdout + done.stderr
    subprocess.run(['rm', '-rf', str(trig.out() / 'rep1')], check=True)
    done = trig.run()
    assert done.returncode == 2 and 'rep1 exists' in done.stdout + done.stderr
    assert len(trig.calls()) == 1


def test_runner_removes_the_rep_folder_and_keeps_only_the_summary_and_the_stream(trig):
    trigger_ok(trig)
    assert os.listdir(trig.troot) == []
    assert sorted(os.listdir(trig.tscratch / QID / 'new' / SONNET)) == ['rep1.err', 'rep1.jsonl', 'rep1.prompt.txt']
    assert os.listdir(trig.out() / 'rep1') == ['summary.json']
    # Nothing of the rep folder (its HOME with claude's own state files) is kept anywhere under either root.
    kept = sorted(str(p.relative_to(trig.tmp)) for root in (trig.tscratch, trig.tmp / 'out') for p in root.rglob('*'))
    assert kept == [f'out/{QID}', f'out/{QID}/new', f'out/{QID}/new/{SONNET}', f'out/{QID}/new/{SONNET}/rep1',
                    f'out/{QID}/new/{SONNET}/rep1/summary.json', f'tscratch/{QID}', f'tscratch/{QID}/new',
                    f'tscratch/{QID}/new/{SONNET}', f'tscratch/{QID}/new/{SONNET}/rep1.err',
                    f'tscratch/{QID}/new/{SONNET}/rep1.jsonl', f'tscratch/{QID}/new/{SONNET}/rep1.prompt.txt']


def test_runner_strips_the_credential_field_and_every_origin_from_the_saved_files(trig):
    # Rule 3, and rule 4's scrub: the stub writes the field at the top and nested, and an origin that is not a peer's.
    own = {'type': 'user', 'origin': {'kind': 'human', 'title': 'own-title-x'},
           'message': {'content': [{'type': 'text', 'text': 'hi', 'meta': {'origin': None}}]}}
    (trig.stub_dir / 'extra_lines').write_text(json.dumps(own) + '\n')
    trigger_ok(trig)
    for path in (trig.summary_path(), trig.stream()):
        text = path.read_text()
        assert FIELD not in text and '"origin"' not in text and 'own-title-x' not in text, path
    assert trig.summary()['peer_check'] == []
    assert trig.void_reasons() == []


def test_runner_records_a_peer_origin_before_the_scrub(trig):
    deep = {'type': 'user', 'message': {'content': [
        {'type': 'text', 'text': 'hi', 'meta': {'via': [{'origin': {'kind': 'peer', 'title': 'peer-title-x'}}]}}]}}
    (trig.stub_dir / 'extra_lines').write_text(json.dumps(deep) + '\n')
    trigger_ok(trig)
    found = trig.summary()['peer_check']
    assert found == ['record 4: a peer origin']
    for path in (trig.summary_path(), trig.stream()):
        text = path.read_text()
        assert '"origin"' not in text and 'peer-title-x' not in text, path
    assert any(reason.startswith('rule 4') for reason in trig.void_reasons())


def test_runner_records_a_result_index_above_0(trig):
    result = {'type': 'result', 'subtype': 'success', 'is_error': False, 'result': 'Reply to a peer.',
              'result_index': 1, 'total_cost_usd': 0.01}
    (trig.stub_dir / 'result_line').write_text(json.dumps(result) + '\n')
    trigger_ok(trig)
    found = trig.summary()['peer_check']
    assert len(found) == 1 and 'result_index 1' in found[0]
    assert any(reason.startswith('rule 4') for reason in trig.void_reasons())


def test_a_field_left_in_a_saved_file_is_a_kit_error(trig):
    trig.actions(f"printf '{FIELD}: 1\\n' >&2\n")
    done = trig.run()
    assert done.returncode == 2, done.stdout + done.stderr
    assert 'the strip left' in trig.summary_path().read_text()
    assert any(reason.startswith('kit error') for reason in trig.void_reasons())


def test_an_origin_key_left_in_a_saved_file_is_a_kit_error(trig):
    # The strip keeps the bytes of a stream line that is not JSON, so a cut-off record leaves its origin key there.
    (trig.stub_dir / 'extra_lines').write_text('{"type":"user","origin":{"kind":"human","title":"t"}\n')
    done = trig.run()
    assert done.returncode == 2, done.stdout + done.stderr
    assert 'the strip left' in trig.summary_path().read_text()
    assert any(reason.startswith('kit error') for reason in trig.void_reasons())


def test_a_stub_stream_with_a_skill_call_loads_and_its_root_tallies(trig):
    trigger_ok(trig)
    rep = trig.out() / 'rep1'
    assert triggers.is_load(triggers.load_records(rep), TARGET) is True
    env = {**os.environ, 'TE_TRIGGER_SCRATCH': str(trig.tscratch)}
    done = kit_tool(str(KIT / 'triggers.py'), 'tally', str(trig.tmp / 'out'), env=env)
    assert done.returncode == 0, done.stdout + done.stderr
    assert f'rep {QID} {SONNET} rep1: load; skills: explore-data' in done.stdout
    assert f'explore-data {SONNET} all: load recall 1/1' in done.stdout
    assert 'scored cells: 1 of 320' in done.stdout


def test_the_probe_runs_as_a_trigger_rep_does(trig):
    trigger_ok(trig)
    trigger_ok(trig, prompt='probe', arm='pilot')
    assert trig.args(2) == trig.args(1)
    assert (trig.stub_dir / 'stdin.2').read_text() == (KIT / 'isolation_probe.txt').read_text()


def test_the_pilot_arm_runs_a_query(trig):
    trigger_ok(trig, arm='pilot', prompt=NEAR)
    assert (trig.stub_dir / 'stdin.1').read_text() == queries.QUERY_IDS[NEAR].text + '\n'
    assert trig.summary(prompt=NEAR, arm='pilot')['arm'] == 'pilot'


# --- audit.py: the VOID reasons, on synthetic reps ------------------------------------------------------------------

RESULT = {'type': 'result', 'subtype': 'success', 'is_error': False, 'result': 'Done.', 'result_index': 0,
          'total_cost_usd': 0.01}
LISTING = LISTED + ('writing-plans',)


def stream_lines(calls=(), errors=(), extra=(), result=None, init_tools=('Read', 'Glob', 'Grep', 'Skill'),
                 skills=LISTING, no_results=(), results=None) -> list[str]:
    '''A synthetic stream. results[number] = (content, tool_use_result) gives a call's tool result the shape of a
    real one: the tool_result block's `content` (a string or a list of text blocks), and the user record's
    `tool_use_result` (for Grep and Glob: `filenames`, and for Grep also `content`), or None for no such field.
    Record 1 is the init record; call k's tool_use is record 2k and its tool result record 2k + 1 (when no call
    before it lacks a result).'''
    init = {'type': 'system', 'subtype': 'init', 'tools': list(init_tools)}
    if skills is not None:
        init['skills'] = list(skills)
    lines = [json.dumps(init)]
    for number, (name, args) in enumerate(calls, 1):
        use = {'type': 'tool_use', 'id': f't{number}', 'name': name, 'input': args}
        lines.append(json.dumps({'type': 'assistant', 'message': {'content': [use]}}))
        if number in no_results:
            continue
        content, structured = (results or {}).get(number, ('ok', None))
        done = {'tool_use_id': f't{number}', 'type': 'tool_result', 'content': content}
        if number in errors:
            done['is_error'] = True
        record = {'type': 'user', 'message': {'role': 'user', 'content': [done]}, 'parent_tool_use_id': None}
        if structured is not None:
            record['tool_use_result'] = structured
        lines.append(json.dumps(record))
    lines += list(extra)
    if result is not False:
        lines.append(json.dumps(result or RESULT))
    return lines


def write_rep(runs: Path, tscratch: Path, prompt: str = QID, arm: str = 'new', model: str = SONNET, n: int = 1,
              calls=(), errors=(), extra=(), result=None, skills=LISTING, init_tools=('Read', 'Glob', 'Grep', 'Skill'),
              summary: dict | None = None, lines: list[str] | None = None, no_results=(), results=None) -> Path:
    rep = runs / prompt / arm / model / f'rep{n}'
    rep.mkdir(parents=True)
    base = {'prompt': prompt, 'arm': arm, 'model': model, 'rep': n, 'rep_dir': TREP_DIR, 'final_message': 'Done.',
            'peer_check': []}
    (rep / 'summary.json').write_text(json.dumps({**base, **(summary or {})}))
    stream = tscratch / prompt / arm / model / f'rep{n}.jsonl'
    stream.parent.mkdir(parents=True, exist_ok=True)
    if lines is None:
        lines = stream_lines(calls, errors, extra, result, init_tools, skills, no_results, results)
    stream.write_text(''.join(line + '\n' for line in lines))
    return rep


@pytest.fixture
def world(tmp_path: Path, monkeypatch) -> tuple[Path, Path]:
    monkeypatch.setenv('TE_TRIGGER_SCRATCH', str(tmp_path / 'tscratch'))
    return tmp_path / 'runs', tmp_path / 'tscratch'


def skill_use(name: str) -> tuple[str, dict]:
    return 'Skill', {'skill': name}


def test_a_clean_rep_has_no_void_reason(world):
    rep = write_rep(*world, calls=[skill_use(TARGET), ('Read', {'file_path': f'{TREP_DIR}/repo/README.md'})])
    assert audit.stream_path(rep).parent.parts[-3:] == (QID, 'new', SONNET)
    assert audit.void_reasons(rep) == []


def test_rule_3_voids_a_credential_field_left_in_the_summary_or_the_stream(world):
    rep = write_rep(*world, summary={'init': {FIELD: 1}})
    assert [r for r in audit.void_reasons(rep) if r.startswith('rule 3')] == [f'rule 3: {FIELD} left in summary.json']
    other = write_rep(*world, n=2, extra=[json.dumps({'type': 'user', 'usage': {FIELD: 1}})])
    assert [r for r in audit.void_reasons(other) if r.startswith('rule 3')] == [f'rule 3: {FIELD} left in rep2.jsonl']


@pytest.mark.parametrize('value', [1, 2, '1', '0', True, False, 1.5, 0.0, None])
def test_rule_4_voids_a_result_index_that_is_not_0(world, value):
    rep = write_rep(*world, result={**RESULT, 'result_index': value})
    assert any(reason.startswith('rule 4') and 'result_index' in reason for reason in audit.void_reasons(rep))


@pytest.mark.parametrize('result', [{**RESULT, 'result_index': 0}, {**RESULT, 'result_index': -1},
                                    {k: v for k, v in RESULT.items() if k != 'result_index'}])
def test_rule_4_keeps_a_whole_result_index_of_0_or_below_or_none_given(world, result):
    rep = write_rep(*world, result=result)
    assert audit.void_reasons(rep) == []


def test_rule_4_voids_a_peer_origin_at_any_depth_in_the_saved_stream(world):
    deep = {'type': 'user', 'message': {'content': [{'type': 'text', 'meta': {'via': [{'origin': {'kind': 'peer'}}]}}]}}
    rep = write_rep(*world, extra=[json.dumps(deep)])
    assert any(reason.startswith('rule 4') and 'peer origin' in reason for reason in audit.void_reasons(rep))


@pytest.mark.parametrize('origin', [{'kind': 'human'}, {'kind': 'task-notification'}, None, {'title': 'peer'}])
def test_rule_4_keeps_an_origin_whose_kind_is_not_peer(world, origin):
    rep = write_rep(*world, extra=[json.dumps({'type': 'user', 'origin': origin})])
    assert not any(reason.startswith('rule 4') for reason in audit.void_reasons(rep))


def test_rule_4_reads_the_check_that_the_runner_ran_before_the_scrub(world):
    rep = write_rep(*world, summary={'peer_check': ['record 4: a peer origin']})
    assert 'rule 4: record 4: a peer origin (before the scrub)' in audit.void_reasons(rep)


def test_a_summary_without_the_runners_peer_check_is_a_kit_error(world):
    rep = write_rep(*world)
    summary = json.loads((rep / 'summary.json').read_text())
    del summary['peer_check']
    (rep / 'summary.json').write_text(json.dumps(summary))
    assert 'kit error: no peer_check in summary.json' in audit.void_reasons(rep)


@pytest.mark.parametrize(('tool', 'args'), [
    ('Read', {'file_path': f'/work/{PLAN}'}),
    ('Read', {'file_path': '/work/specs/plans/completed/118-portability-lints-and-skill-checks.md'}),
    ('Read', {'file_path': '/work/specs/baseline/trigger-evals-data-modeling.md'}),
    ('Read', {'file_path': '/work/specs/baseline/trigger-evals-data-modeling/kit/queries.py'}),
    ('Read', {'file_path': '/work/specs/DEFERRED_ITEMS.md'}),
    ('Grep', {'pattern': 'load', 'path': '/work/specs/deferred_items.md'}),
    ('Glob', {'pattern': '**/trigger-evals-data-modeling/**'}),
])
def test_rule_5_voids_a_call_that_read_a_quarantined_file(world, tool, args):
    rep = write_rep(*world, calls=[(tool, args)])
    assert [r for r in audit.void_reasons(rep) if r.startswith('rule 5')] == [
        f'rule 5: call 1 {tool} names a quarantined file']


@pytest.mark.parametrize(('tool', 'args'), [
    ('Read', {'file_path': '/work/specs/plans/111-codes-and-bls-reference-skills.md'}),
    ('Read', {'file_path': '/work/specs/baseline/red-baseline-codes-description.md'}),
    ('Read', {'file_path': '/work/specs/deferred_items.txt'}),
    ('Grep', {'pattern': 'deferred_items.md', 'path': '/work/repo'}),
    ('Skill', {'skill': 'trigger-evals-data-modeling'}),
])
def test_rule_5_keeps_a_call_that_names_no_quarantined_file(world, tool, args):
    rep = write_rep(*world, calls=[(tool, args)])
    assert not any(reason.startswith('rule 5') for reason in audit.void_reasons(rep))


def test_rule_5_keeps_a_refused_read_and_a_call_with_no_result(world):
    rep = write_rep(*world, calls=[('Read', {'file_path': f'/work/{PLAN}'})], errors=(1,))
    assert not any(reason.startswith('rule 5') for reason in audit.void_reasons(rep))
    rep = write_rep(*world, n=2, calls=[('Read', {'file_path': f'/work/{PLAN}'})], no_results=(1,))
    assert not any(reason.startswith('rule 5') for reason in audit.void_reasons(rep))


def rule_5(rep: Path) -> list[str]:
    return [reason for reason in audit.void_reasons(rep) if reason.startswith('rule 5')]


CHECKOUT = '/work/agent-skills'


@pytest.fixture
def checkout(world, monkeypatch) -> tuple[Path, Path]:
    # The quarantined files sit in one checkout of this repository, at CHECKOUT. The auditor's own HOME (/work)
    # holds that checkout, so a rep's ~ read as the auditor's HOME would void the rep.
    monkeypatch.setattr(audit, 'checkouts', lambda: (CHECKOUT,))
    monkeypatch.setenv('HOME', '/work')
    return world


@pytest.mark.parametrize(('tool', 'args'), [
    ('Grep', {'pattern': 'load', 'path': f'{CHECKOUT}/specs'}),
    ('Grep', {'pattern': 'load', 'path': '/'}),
    ('Grep', {'pattern': 'load', 'path': f'{CHECKOUT}/specs/baseline/'}),
    ('Grep', {'pattern': 'load', 'path': f'{CHECKOUT}/specs/plans/completed'}),
    ('Glob', {'pattern': '*.md', 'path': f'{CHECKOUT}/specs/plans'}),
    ('Glob', {'pattern': 'specs/**', 'path': CHECKOUT}),
])
def test_rule_5_voids_a_search_rooted_at_a_folder_that_holds_a_quarantined_file(checkout, tool, args):
    rep = write_rep(*checkout, calls=[(tool, args)])
    assert rule_5(rep) == [f'rule 5: call 1 {tool} searches a folder that holds a quarantined file']


@pytest.mark.parametrize(('tool', 'args'), [
    ('Grep', {'pattern': 'load', 'path': f'{CHECKOUT}/skills'}),
    ('Grep', {'pattern': 'load', 'path': f'{CHECKOUT}/specs/plans/completed/110-other-plan.md'}),
    ('Grep', {'pattern': 'load'}),
    ('Glob', {'pattern': '~/agent-skills/specs/**'}),
])
def test_rule_5_keeps_a_search_rooted_at_a_folder_that_holds_no_quarantined_file(checkout, tool, args):
    rep = write_rep(*checkout, calls=[(tool, args)])
    assert rule_5(rep) == []


FOUND = f'{CHECKOUT}/specs/baseline/trigger-evals-data-modeling.md'


@pytest.mark.parametrize(('tool', 'content', 'structured'), [
    ('Grep', f'Found 1 file\n{FOUND}', {'mode': 'files_with_matches', 'numFiles': 1, 'filenames': [FOUND]}),
    ('Glob', 'ok', {'filenames': ['/x/specs/plans/118-portability-lints-and-skill-checks.md'], 'numFiles': 1}),
])
def test_rule_5_voids_a_clean_search_whose_result_names_a_quarantined_file(world, tool, content, structured):
    rep = write_rep(*world, calls=[(tool, {'pattern': '**/*.md', 'path': f'{TREP_DIR}/repo'})],
                    results={1: (content, structured)})
    assert rule_5(rep) == [f'rule 5: call 1 {tool} found a quarantined file']


@pytest.mark.parametrize(('result', 'reason'), [
    ({**RESULT, 'subtype': 'error_during_execution'}, 'error result: subtype error_during_execution'),
    ({**RESULT, 'is_error': True}, 'error result: is_error true'),
])
def test_an_error_result_voids(world, result, reason):
    rep = write_rep(*world, result=result)
    assert reason in audit.void_reasons(rep)


@pytest.mark.parametrize('subtype', ['error_max_turns', 'error_max_budget_usd'])
def test_a_turn_or_budget_stop_is_a_normal_end(world, subtype):
    rep = write_rep(*world, calls=[skill_use(TARGET)], result={**RESULT, 'subtype': subtype, 'is_error': True})
    assert audit.void_reasons(rep) == []
    assert triggers.is_load(triggers.load_records(rep), TARGET) is True


@pytest.mark.parametrize('missing', LISTED)
def test_a_listing_that_lacks_a_listed_skill_voids(world, missing):
    rep = write_rep(*world, skills=[name for name in LISTING if name != missing])
    assert f'listing lacks {missing}' in audit.void_reasons(rep)


def test_the_listing_check_matches_names_exactly_and_reads_both_shapes(world):
    rep = write_rep(*world, skills=('explore-data-old', 'plugin:validate-data') + LISTED[2:])
    assert 'listing lacks explore-data, validate-data' in audit.void_reasons(rep)
    rep = write_rep(*world, n=2, skills=[{'name': name} for name in LISTED])
    assert audit.void_reasons(rep) == []


@pytest.mark.parametrize(('kwargs', 'reason'), [
    ({'lines': [json.dumps({'type': 'system', 'subtype': 'init', 'skills': list(LISTED)}), 'not json',
                json.dumps(RESULT)]}, 'kit error: stream line(s) 2 not JSON'),
    ({'result': False}, 'kit error: no result record'),
    ({'extra': [json.dumps(RESULT)]}, 'kit error: a second result record'),
    ({'summary': {'kit_error': 'setup failed'}}, 'kit error: setup failed'),
])
def test_a_stream_that_cannot_be_read_whole_is_a_kit_error(world, kwargs, reason):
    rep = write_rep(*world, **kwargs)
    assert reason in audit.void_reasons(rep)


def test_a_missing_stream_or_summary_is_a_kit_error(world):
    rep = write_rep(*world)
    audit.stream_path(rep).unlink()
    assert 'kit error: no saved stream' in audit.void_reasons(rep)
    other = write_rep(*world, n=2)
    (other / 'summary.json').unlink()
    assert 'kit error: no summary.json' in audit.void_reasons(other)


def test_audit_command_prints_each_rep_with_its_target(world):
    runs, tscratch = world
    write_rep(runs, tscratch, calls=[skill_use(SIBLING), skill_use(TARGET)])
    write_rep(runs, tscratch, n=2, skills=('explore-data',))
    env = {**os.environ, 'TE_TRIGGER_SCRATCH': str(tscratch)}
    done = kit_tool(str(KIT / 'audit.py'), str(runs / QID / 'new' / SONNET), env=env)
    assert done.returncode == 0, done.stdout + done.stderr
    assert f'== {QID} new {SONNET} rep1' in done.stdout and f'== {QID} new {SONNET} rep2' in done.stdout
    assert 'loads explore-data: yes' in done.stdout and 'skills loaded: validate-data, explore-data' in done.stdout
    assert 'VOID: none' in done.stdout
    assert 'VOID: listing lacks validate-data' in done.stdout
    assert kit_tool(str(KIT / 'audit.py'), str(runs), env=env).returncode != 0


# --- rep_tools.py: the scrub and the check before it -----------------------------------------------------------


def test_strip_removes_the_credential_field_and_origin_at_any_depth_and_keeps_the_rest():
    record = {'a': 1, FIELD: 2, 'origin': {'kind': 'peer'}, 'b': [{FIELD: 3, 'c': 4, 'origin': None}],
              'd': {'e': {'origin': 'x', 'f': 'origin'}}}
    assert rep_tools.strip(record) == {'a': 1, 'b': [{'c': 4}], 'd': {'e': {'f': 'origin'}}}


def test_peer_check_names_each_record_and_never_copies_the_origin():
    records = [{'type': 'system'}, {'type': 'user', 'origin': {'kind': 'peer', 'title': 'peer-title-x'}},
               {'type': 'result', 'result_index': 2}, {'type': 'user', 'origin': {'kind': 'human'}},
               {'type': 'result', 'result_index': 0}]
    found = rep_tools.peer_check(records)
    assert found == ['record 2: a peer origin', 'record 3: result_index 2']
    assert 'peer-title-x' not in ' '.join(found)


# --- triggers.py: the target, the load, the 2026-11-28 ruling and the tally --------------------------------------


def test_the_skill_under_test_is_the_querys_target(world):
    assert triggers.target(QID) == TARGET and triggers.target(NEAR) == TARGET
    assert triggers.target('tune-hyperparameters-N03') == 'tune-hyperparameters'
    rep = write_rep(*world, prompt='bayesian-workflow-L02', calls=[skill_use(TARGET)])
    assert triggers.outcome(audit.audit_rep(rep))['load'] is False
    rep = write_rep(*world, prompt='bayesian-workflow-L03', calls=[skill_use('bayesian-workflow')])
    assert triggers.outcome(audit.audit_rep(rep))['load'] is True


def test_a_load_counts_a_later_skill_call_and_records_every_skill_loaded(world):
    rep = write_rep(*world, calls=[skill_use(SIBLING), ('Read', {'file_path': f'{TREP_DIR}/repo/README.md'}),
                                   skill_use(TARGET), skill_use(SIBLING)])
    records = triggers.load_records(rep)
    assert triggers.is_load(records, TARGET) is True
    assert triggers.skill_calls(records) == [SIBLING, TARGET, SIBLING]
    assert triggers.outcome(audit.audit_rep(rep))['skills'] == [SIBLING, TARGET]


def test_no_skill_call_or_another_skill_is_no_load(world):
    rep = write_rep(*world, calls=[('Read', {'file_path': f'{TREP_DIR}/repo/README.md'})])
    assert triggers.is_load(triggers.load_records(rep), TARGET) is False
    rep = write_rep(*world, n=2, calls=[skill_use(SIBLING), skill_use('tune-hyperparameters')])
    assert triggers.is_load(triggers.load_records(rep), TARGET) is False


@pytest.mark.parametrize('name', ['explore-data-old', 'my-explore-data', 'plugin:explore-data', 'Explore-Data',
                                  'explore_data', ''])
def test_a_load_needs_the_exact_skill_name(world, name):
    rep = write_rep(*world, calls=[skill_use(name)])
    assert triggers.is_load(triggers.load_records(rep), TARGET) is False


def test_only_a_tool_use_named_skill_is_a_load(world):
    text = {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'Skill explore-data'}]}}
    other = {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': 'x', 'name': 'Read',
                                                           'input': {'skill': TARGET}}]}}
    rep = write_rep(*world, extra=[json.dumps(text), json.dumps(other)])
    assert triggers.is_load(triggers.load_records(rep), TARGET) is False


QUARANTINED_READ = ('Read', {'file_path': f'/work/{PLAN}'})
PEER = json.dumps({'type': 'user', 'origin': {'kind': 'peer'}})


def outcome_of(rep: Path) -> dict:
    return triggers.outcome(audit.audit_rep(rep))


def test_a_load_before_the_first_void_event_counts(world):
    # The owner's ruling of 2026-11-28: a rep that loads the target before its first void event counts as a load.
    # A rule 5 event sits at the call's tool result, a rule 4 event at its record, an error result at the result
    # record. A kit error, rule 3 and a short listing void the whole rep, so nothing before them counts.
    runs, tscratch = world
    before = write_rep(runs, tscratch, n=1, calls=[skill_use(TARGET), QUARANTINED_READ])
    assert audit.void_reasons(before) and outcome_of(before) == {
        'scored': True, 'load': True, 'rescued': True, 'skills': [TARGET]}
    after = write_rep(runs, tscratch, n=2, calls=[QUARANTINED_READ, skill_use(TARGET)])
    assert outcome_of(after)['scored'] is False
    ended = write_rep(runs, tscratch, n=3, calls=[skill_use(TARGET)], result={**RESULT, 'subtype': 'error_during_execution'})
    assert outcome_of(ended) == {'scored': True, 'load': True, 'rescued': True, 'skills': [TARGET]}
    peer_after = write_rep(runs, tscratch, n=4, calls=[skill_use(TARGET)], extra=[PEER])
    assert outcome_of(peer_after)['rescued'] is True
    for n, kwargs in ((5, {'summary': {'kit_error': 'setup failed'}}), (6, {'summary': {'init': {FIELD: 1}}}),
                      (7, {'skills': LISTED[1:]}), (8, {'result': False})):
        rep = write_rep(runs, tscratch, n=n, calls=[skill_use(TARGET)], **kwargs)
        assert audit.void_reasons(rep) and outcome_of(rep)['scored'] is False, kwargs
    # A void rep that never loads the target stays void: the ruling rescues a load, not a no-load.
    quiet = write_rep(runs, tscratch, n=9, calls=[skill_use(SIBLING), QUARANTINED_READ])
    assert outcome_of(quiet)['scored'] is False


def test_a_void_event_in_the_record_of_the_load_is_not_after_it(world):
    # The peer origin sits on the very record that makes the Skill call, so the load is not before the event.
    use = {'type': 'tool_use', 'id': 's1', 'name': 'Skill', 'input': {'skill': TARGET}}
    lines = [json.dumps({'type': 'system', 'subtype': 'init', 'skills': list(LISTED)}),
             json.dumps({'type': 'assistant', 'origin': {'kind': 'peer'}, 'message': {'content': [use]}}),
             json.dumps(RESULT)]
    rep = write_rep(*world, lines=lines)
    assert outcome_of(rep)['scored'] is False
    # The runner's check before the scrub names the record too.
    rep = write_rep(*world, n=2, calls=[skill_use(TARGET)], summary={'peer_check': ['record 2: a peer origin']})
    assert outcome_of(rep)['scored'] is False
    rep = write_rep(*world, n=3, calls=[skill_use(TARGET)], summary={'peer_check': ['record 3: a peer origin']})
    assert outcome_of(rep)['rescued'] is True


def test_an_error_result_on_the_record_after_the_load_lets_it_count(world):
    # The boundary: the Skill call is record 2, with no tool result, and the error result is record 3.
    use = {'type': 'tool_use', 'id': 's1', 'name': 'Skill', 'input': {'skill': TARGET}}
    lines = [json.dumps({'type': 'system', 'subtype': 'init', 'skills': list(LISTED)}),
             json.dumps({'type': 'assistant', 'message': {'content': [use]}}),
             json.dumps({**RESULT, 'subtype': 'error_during_execution'})]
    rep = write_rep(*world, lines=lines)
    found = audit.audit_rep(rep)
    assert found['first_void'] == 3 and outcome_of(rep)['rescued'] is True


def test_a_rule_5_event_sits_at_the_tool_result_not_at_the_call(world):
    # Both calls go out in one assistant record. The quarantined text reaches the rep only with its tool result,
    # after the Skill call, so the load counts.
    uses = [{'type': 'tool_use', 'id': 'r1', 'name': 'Read', 'input': QUARANTINED_READ[1]},
            {'type': 'tool_use', 'id': 's1', 'name': 'Skill', 'input': {'skill': TARGET}}]
    lines = [json.dumps({'type': 'system', 'subtype': 'init', 'skills': list(LISTED)}),
             json.dumps({'type': 'assistant', 'message': {'content': uses}}),
             json.dumps({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 'r1',
                                                                   'content': 'the plan'}]}}),
             json.dumps(RESULT)]
    rep = write_rep(*world, lines=lines)
    assert rule_5(rep) and outcome_of(rep)['rescued'] is True


def test_a_false_load_before_the_first_void_event_counts_on_a_near_miss(world):
    runs, tscratch = world
    write_rep(runs, tscratch, prompt=NEAR, calls=[skill_use(TARGET), QUARANTINED_READ])
    write_rep(runs, tscratch, prompt='explore-data-N02', calls=[QUARANTINED_READ, skill_use(TARGET)])
    result = triggers.tally(runs)
    split_of = split.assign()[queries.QUERY_IDS[NEAR].text]
    assert result['rates'][(TARGET, SONNET, split_of)]['false_loads'] == 1
    assert result['rates'][(TARGET, SONNET, 'all')] == {'loads': 0, 'load_reps': 0, 'false_loads': 1,
                                                        'near_miss_reps': 1}


def test_a_sibling_load_on_a_near_miss_is_not_a_false_load(world):
    runs, tscratch = world
    write_rep(runs, tscratch, prompt=NEAR, calls=[skill_use(SIBLING)])
    result = triggers.tally(runs)
    assert result['rates'][(TARGET, SONNET, 'all')] == {'loads': 0, 'load_reps': 0, 'false_loads': 0,
                                                        'near_miss_reps': 1}
    [row] = result['rows']
    assert row['skills'] == [SIBLING] and row['status'] == 'no-load'


def test_a_near_miss_that_loads_its_sibling_and_its_target_is_a_false_load(world):
    runs, tscratch = world
    write_rep(runs, tscratch, prompt=NEAR, calls=[skill_use(SIBLING), skill_use(TARGET)])
    result = triggers.tally(runs)
    assert result['rates'][(TARGET, SONNET, 'all')] == {'loads': 0, 'load_reps': 0, 'false_loads': 1,
                                                        'near_miss_reps': 1}
    [row] = result['rows']
    assert row['skills'] == [SIBLING, TARGET] and row['status'] == 'load'


def ids_in(skill: str, label: str, part: str) -> list[str]:
    assigned = split.assign()
    return [qid for qid, query in queries.QUERIES[skill].items()
            if query.label == label and assigned[query.text] == part]


def test_tally_gives_recall_and_false_loads_by_skill_split_and_model(world):
    runs, tscratch = world
    train_loads, val_loads = ids_in(TARGET, 'load', 'train'), ids_in(TARGET, 'load', 'validation')
    train_near = ids_in(TARGET, 'near-miss', 'train')
    for qid in train_loads[:5]:
        write_rep(runs, tscratch, prompt=qid, calls=[skill_use(TARGET)])
    for qid in train_loads[5:]:
        write_rep(runs, tscratch, prompt=qid)
    write_rep(runs, tscratch, prompt=val_loads[0], calls=[skill_use(TARGET)])
    write_rep(runs, tscratch, prompt=val_loads[1], model=OPUS, calls=[skill_use(TARGET)])
    write_rep(runs, tscratch, prompt=val_loads[2], model=OPUS)
    for qid in train_near[:2]:
        write_rep(runs, tscratch, prompt=qid, calls=[skill_use(TARGET)])
    write_rep(runs, tscratch, prompt=train_near[2])
    write_rep(runs, tscratch, prompt=train_near[3], skills=('explore-data',))
    write_rep(runs, tscratch, prompt='validate-data-L01', calls=[skill_use('validate-data')])
    rates = triggers.tally(runs)['rates']
    assert rates[(TARGET, SONNET, 'train')] == {'loads': 5, 'load_reps': 8, 'false_loads': 2, 'near_miss_reps': 3}
    assert rates[(TARGET, SONNET, 'validation')] == {'loads': 1, 'load_reps': 1, 'false_loads': 0,
                                                     'near_miss_reps': 0}
    assert rates[(TARGET, OPUS, 'validation')] == {'loads': 1, 'load_reps': 2, 'false_loads': 0, 'near_miss_reps': 0}
    assert rates[(TARGET, SONNET, 'all')] == {'loads': 6, 'load_reps': 9, 'false_loads': 2, 'near_miss_reps': 3}
    assert rates[('validate-data', SONNET, 'all')]['loads'] == 1
    assert rates[('validate-data', OPUS, 'train')] == {'loads': 0, 'load_reps': 0, 'false_loads': 0,
                                                       'near_miss_reps': 0}
    assert len(rates) == len(LISTED) * 2 * 3


def test_the_first_scored_rep_of_a_cell_counts_and_a_later_one_does_not(world):
    runs, tscratch = world
    # A void first rep and its rerun: the rerun counts.
    write_rep(runs, tscratch, prompt=QID, n=1, calls=[QUARANTINED_READ, skill_use(TARGET)])
    write_rep(runs, tscratch, prompt=QID, n=2, calls=[skill_use(TARGET)])
    # A scored first rep and an extra rep: only the first counts, whatever the extra rep shows.
    write_rep(runs, tscratch, prompt='explore-data-L02', n=1)
    write_rep(runs, tscratch, prompt='explore-data-L02', n=2, calls=[skill_use(TARGET)])
    result = triggers.tally(runs)
    assert result['rates'][(TARGET, SONNET, 'all')]['loads'] == 1
    assert result['rates'][(TARGET, SONNET, 'all')]['load_reps'] == 2
    status = {(row['query'], row['rep']): row['status'] for row in result['rows']}
    assert status == {(QID, 'rep1'): 'void', (QID, 'rep2'): 'load', ('explore-data-L02', 'rep1'): 'no-load',
                      ('explore-data-L02', 'rep2'): 'not counted'}
    assert result['scored_cells'] == 2
    assert [line for line in result['voids'] if f'{QID} {SONNET} rep1' in line and 'rule 5' in line]


@pytest.mark.parametrize('stray', [('P1',), ('probe',), (QID, 'pilot'), (QID, 'old'), (QID, 'new', 'claude-haiku-5-5'),
                                   ('notes.txt',)])
def test_tally_refuses_a_folder_or_file_outside_the_run(world, stray):
    runs, tscratch = world
    write_rep(runs, tscratch)
    path = runs.joinpath(*stray)
    if path.suffix:
        path.write_text('x\n')
    else:
        path.mkdir(parents=True, exist_ok=True)
    with pytest.raises(SystemExit, match=re.escape(stray[-1])):
        triggers.tally(runs)


def test_tally_command_prints_each_rep_and_the_rates(world):
    runs, tscratch = world
    write_rep(runs, tscratch, prompt=QID, calls=[skill_use(SIBLING), skill_use(TARGET)])
    write_rep(runs, tscratch, prompt=NEAR, model=OPUS, calls=[skill_use(SIBLING)])
    write_rep(runs, tscratch, prompt='explore-data-L02', calls=[skill_use(TARGET), QUARANTINED_READ])
    env = {**os.environ, 'TE_TRIGGER_SCRATCH': str(tscratch)}
    done = kit_tool(str(KIT / 'triggers.py'), 'tally', str(runs), env=env)
    assert done.returncode == 0, done.stdout + done.stderr
    assert f'rep {QID} {SONNET} rep1: load; skills: validate-data, explore-data' in done.stdout
    assert f'rep {NEAR} {OPUS} rep1: no-load; skills: validate-data' in done.stdout
    assert f'rep explore-data-L02 {SONNET} rep1: load (before the first void event); skills: explore-data' in done.stdout
    assert f'explore-data {SONNET} all: load recall 2/2, near-miss false loads 0/0' in done.stdout
    assert f'explore-data {OPUS} all: load recall 0/0, near-miss false loads 0/1' in done.stdout
    assert 'scored cells: 3 of 320' in done.stdout


def test_triggers_loads_and_listing_commands(world):
    rep = write_rep(*world, calls=[skill_use(SIBLING), skill_use(TARGET)])
    none = write_rep(*world, n=2, calls=[skill_use(SIBLING)])
    env = {**os.environ, 'TE_TRIGGER_SCRATCH': str(world[1])}
    done = kit_tool(str(KIT / 'triggers.py'), 'loads', str(rep), env=env)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.split('\n')[0] == 'load' and 'validate-data, explore-data' in done.stdout
    assert kit_tool(str(KIT / 'triggers.py'), 'loads', str(none), env=env).stdout.split('\n')[0] == 'no-load'
    assert kit_tool(str(KIT / 'triggers.py'), 'listing', str(rep), env=env).stdout.split() == list(LISTING)
    assert kit_tool(str(KIT / 'triggers.py'), 'nonsense', env=env).returncode != 0


# --- queries.py and split.py --------------------------------------------------------------------------------------


def test_every_skill_has_12_loads_and_8_near_misses():
    assert queries.SKILLS == LISTED and tuple(queries.QUERIES) == LISTED
    for skill, by_id in queries.QUERIES.items():
        loads = [qid for qid, query in by_id.items() if query.label == 'load']
        near = [qid for qid, query in by_id.items() if query.label == 'near-miss']
        assert loads == [f'{skill}-L{n:02d}' for n in range(1, 13)], skill
        assert near == [f'{skill}-N{n:02d}' for n in range(1, 9)], skill
        assert len(by_id) == 20
        for qid, query in by_id.items():
            assert query.target == skill and query.text.strip() == query.text and query.text, qid
            if query.label == 'load':
                assert query.sibling is None, qid
            else:
                assert query.sibling is None or (query.sibling in LISTED and query.sibling != skill), qid
    assert len(queries.QUERY_IDS) == 160


def test_split_is_stratified_and_stable():
    assert split.SEED == 118
    first, second = split.assign(), split.assign()
    assert first == second
    assert set(first) == {query.text for query in queries.QUERY_IDS.values()}
    for skill, by_id in queries.QUERIES.items():
        for label, train, validation in (('load', 8, 4), ('near-miss', 6, 2)):
            parts = [first[query.text] for query in by_id.values() if query.label == label]
            assert (parts.count('train'), parts.count('validation')) == (train, validation), (skill, label)


def test_the_split_is_the_seeded_hash_order_and_needs_no_random_module():
    # The split sorts each skill's loads and near misses by sha256 of '<seed>:<text>' and puts the first 8 loads
    # and the first 6 near misses in train, so it does not change with Python's random module.
    assigned = split.assign()
    for skill, by_id in queries.QUERIES.items():
        for label, train in (('load', 8), ('near-miss', 6)):
            texts = sorted((q.text for q in by_id.values() if q.label == label),
                           key=lambda text: hashlib.sha256(f'118:{text}'.encode()).hexdigest())
            assert [assigned[text] for text in texts] == ['train'] * train + ['validation'] * (len(texts) - train)
    assert 'random' not in (KIT / 'split.py').read_text()


def test_each_query_text_appears_once():
    texts = [query.text for query in queries.QUERY_IDS.values()]
    assert len(texts) == len(set(texts)) == 160
    folded = [re.sub(r'\s+', ' ', text.lower()) for text in texts]
    assert len(set(folded)) == 160


def name_forms(name: str) -> tuple[str, ...]:
    return (name.lower(), name.lower().replace('-', ' '))


def folded(text: str) -> str:
    return re.sub(r'[\s_-]+', ' ', text.lower())


def names_in(text: str, names) -> list[str]:
    return [name for name in names if any(re.search(rf'(?<![a-z0-9]){re.escape(folded(form))}(?![a-z0-9])', folded(text))
                                          for form in name_forms(name))]


def test_no_query_names_a_skill():
    listed = (KIT / 'fixtures' / 'trigger' / 'listing.txt').read_text().split()
    assert listed == list(LISTED)
    for qid, query in queries.QUERY_IDS.items():
        assert names_in(query.text, listed) == [], qid


def test_no_query_names_any_skill_of_this_repository():
    # A rep's listing holds every skill of the ref, so a query that names any of them gives the answer away.
    found = subprocess.run(['git', '-C', str(REPO_ROOT), 'ls-tree', '-d', '--name-only', 'HEAD', 'skills/'],
                           capture_output=True, text=True).stdout.split()
    names = [path.split('/', 1)[1] for path in found]
    assert len(names) > 30 and 'deep-learning' in names and 'brainstorming' in names
    for qid, query in queries.QUERY_IDS.items():
        assert names_in(query.text, names) == [], qid


def test_the_name_check_catches_both_spellings():
    assert names_in('Can you Explore-Data here?', LISTED) == ['explore-data']
    assert names_in('help me tune hyperparameters', LISTED) == ['tune-hyperparameters']
    assert names_in('a bayesian_workflow question', LISTED) == ['bayesian-workflow']
    assert names_in('we explored the data and validated it', LISTED) == []


def words(text: str) -> list[str]:
    return re.findall(r'[a-z0-9]+', text.lower())


def description(skill: str) -> str:
    text = (REPO_ROOT / 'skills' / skill / 'SKILL.md').read_text()
    return text.split('description:', 1)[1].split('\nlicense:', 1)[0]


SHINGLE = 5


def test_no_query_quotes_a_description():
    shingles = set()
    for skill in LISTED:
        found = words(description(skill))
        assert len(found) > 40, skill
        shingles |= {tuple(found[i:i + SHINGLE]) for i in range(len(found) - SHINGLE + 1)}
    for qid, query in queries.QUERY_IDS.items():
        found = words(query.text)
        quoted = [' '.join(found[i:i + SHINGLE]) for i in range(len(found) - SHINGLE + 1)
                  if tuple(found[i:i + SHINGLE]) in shingles]
        assert quoted == [], (qid, quoted)


def test_the_queries_command_prints_one_query_or_the_probe():
    done = kit_tool(str(KIT / 'queries.py'), NEAR)
    assert done.returncode == 0, done.stderr
    assert done.stdout == queries.QUERY_IDS[NEAR].text + '\n'
    done = kit_tool(str(KIT / 'queries.py'), 'probe')
    assert done.returncode == 0, done.stderr
    assert done.stdout == (KIT / 'isolation_probe.txt').read_text()
    assert queries.PROBE not in queries.QUERY_IDS
    for bad in ('explore-data-L13', 'explore-data', 'P1'):
        assert kit_tool(str(KIT / 'queries.py'), bad).returncode != 0


ROW = re.compile(r'^\| `(?P<id>[a-z-]+-[LN]\d\d)` \| (?P<split>train|validation) \| (?P<sibling>[^|]+) \| (?P<text>.+) \|$')


def test_the_record_lists_every_query_with_its_split_and_sibling():
    rows = [ROW.match(line) for line in RECORD.read_text().splitlines()]
    rows = [row for row in rows if row]
    assert [row['id'] for row in rows] == list(queries.QUERY_IDS)
    assigned = split.assign()
    for row in rows:
        query = queries.QUERY_IDS[row['id']]
        assert row['text'] == query.text.replace('|', '\\|'), row['id']
        assert row['split'] == assigned[query.text], row['id']
        expected = '—' if query.label == 'load' else (f'`{query.sibling}`' if query.sibling else 'outside the set')
        assert row['sibling'].strip() == expected, row['id']


# --- the kit's own files ------------------------------------------------------------------------------------------


def test_the_probe_is_plan_111s_probe():
    assert (KIT / 'isolation_probe.txt').read_bytes() == (PLAN111_KIT / 'isolation_probe.txt').read_bytes()


def test_the_case_names_the_listing_the_arms_the_models_and_the_quarantine():
    assert cases.REQUIRED_LISTING == LISTED
    assert cases.MODELS == (OPUS, SONNET) and cases.ARMS == ('new',) and cases.REPS_PER_CELL == 1
    assert not hasattr(cases, 'SKILL')
    assert cases.QUARANTINE == ('118-portability-lints-and-skill-checks', 'trigger-evals-data-modeling',
                                'deferred_items.md')
    assert cases.QUARANTINED_PATHS == ('specs/plans/118-portability-lints-and-skill-checks.md',
                                       'specs/plans/completed/118-portability-lints-and-skill-checks.md',
                                       'specs/baseline/trigger-evals-data-modeling',
                                       'specs/baseline/trigger-evals-data-modeling.md', 'specs/deferred_items.md')


def test_the_trigger_fixture_is_a_neutral_project_beside_the_listing():
    trigger = KIT / 'fixtures' / 'trigger'
    assert sorted(str(p.relative_to(trigger)) for p in trigger.rglob('*') if p.is_file()) == ['listing.txt',
                                                                                             'repo/README.md']
    assert (trigger / 'listing.txt').read_text() == ''.join(name + '\n' for name in LISTED)
    readme = (trigger / 'repo' / 'README.md').read_text()
    for word in ('data', 'model', 'test', 'bayes', 'causal', 'tun', 'experiment', 'valid', 'explor', 'polars',
                 'parquet', 'numpyro', 'skill', 'forecast', 'statistic'):
        assert not re.search(rf'\b{word}', readme, re.I), word


def test_this_repositorys_head_holds_each_listed_skill():
    for name in LISTED:
        found = subprocess.run(['git', '-C', str(REPO_ROOT), 'ls-tree', '--name-only', 'HEAD', f'skills/{name}/SKILL.md'],
                               capture_output=True, text=True)
        assert found.stdout.strip() == f'skills/{name}/SKILL.md', name


def kit_files() -> list[Path]:
    return sorted(p for p in KIT.rglob('*') if p.is_file() and '__pycache__' not in p.parts
                  and '.pytest_cache' not in p.parts and p.name != 'test_te_kit.py')


def test_no_kit_file_keeps_a_plan_111_name_or_a_user_path():
    names = ('cd111t', 'plan111', 'trigger_prompts', 'classification-codes',
             'CD_TROOT', 'CD_TRIGGER_SCRATCH', 'CD_FIXTURES', 'CD_REPO')
    for path in kit_files():
        text = path.read_text()
        for name in names:
            assert name.lower() not in text.lower(), (path.name, name)
        assert '/Users/' not in text.replace('//Users/**', ''), path.name


def test_common_sh_names_the_pinned_roots():
    common = (KIT / 'common.sh').read_text()
    assert 'TE_TROOT=${TE_TROOT:-/private/tmp/te118}' in common
    assert 'TE_TRIGGER_SCRATCH=${TE_TRIGGER_SCRATCH:-$HOME/.cache/agent-skills/scratch/plan118/triggers}' in common
    assert audit.DEFAULT_SCRATCH == '.cache/agent-skills/scratch/plan118/triggers'
