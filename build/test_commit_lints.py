'''Tests for the commit-lint runner, its pre-commit hook, its CI workflow, the
two weekly drift workflows and the advisory skill-scan workflow and wrapper.

Each hook test clones this repository's HEAD into a temporary directory,
copies in the working-tree runner and hook (so the tests exercise the files
under edit), points core.hooksPath at the hook, and commits. Only the clean
commit and the refusal tests run the full lint set in their clone; the two
no-uv tests and the broken-uv test stop before any lint runs. The mode and
workflow tests read the repository's files without cloning, and the workflow
tests parse lints.yml, versions-drift.yml, cc-guide-drift.yml and skill-scan.yml
under .github/workflows/ statically. The skill-scan wrapper tests run a copy of
build/skill_scan.sh in a throwaway repository, with a stub uv that records its
working directory and arguments, so no test downloads the scanner. With a warm
uv cache the file takes about 15 seconds.
'''
import os
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
RUNNER = Path('build/run_commit_lints.sh')
HOOK = Path('build/githooks/pre-commit')
GENERATED = Path('runtimes/gemini/agents/code-reviewer.md')
# What the broken-uv stub prints to stderr: the hook should name the last line only,
# trimmed, since uv indents a closing "Caused by:" line.
UV_NOISE = 'uv: noise before the reason'
UV_REASON = 'Caused by: no cached Python 3.13 and uv is offline'
CHECKS = {'check_frontmatter', 'check_provenance', 'check_snippets',
          'check_conformance', 'declared_dependencies', 'sync_runtime_assets', 'cc_guide_lint',
          'check_links', 'suite_registry', 'versions_check', 'reviewer_block', 'deferral_lint',
          'helper_paths', 'reference_tocs', 'plan_check'}
# The text of skills/writing-plans/scripts/test_deferral_scan.py's PLAN_4 fixture: a
# deferral sentence with no marker, which the deferral lint flags on line 1.
PLAN_4 = '''**Out of scope (deferred to a future plan):** audit §9 P2 — cross-skill wiring (§6), token-economy trims, personalization passes (§7), and the critic items (§8). The audit doc stays in `specs/` until those land.'''


def clean_env(**extra):
    '''os.environ without git's GIT_* variables, plus extra.

    The user and system git configs are switched off (HOME stays, uv needs it), so
    a developer's global hooksPath, identity or aliases cannot change a test's
    outcome. XDG_CONFIG_HOME points at a folder that cannot exist, so git reads no
    default excludes file ($XDG_CONFIG_HOME/git/ignore, else $HOME/.config/git/ignore).
    Anything in extra overrides these defaults.
    '''
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1',
               XDG_CONFIG_HOME='/dev/null/no-xdg-config')
    env.update(extra)
    return env


def git(repo, *args, env=None, check=True):
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True,
                          text=True, env=env or clean_env(), check=check)


def head(repo):
    return git(repo, 'rev-parse', 'HEAD').stdout.strip()


def commit(repo, *args, env=None):
    return git(repo, 'commit', '--quiet', *args, env=env, check=False)


def failed_names(result):
    '''The check names on the runner's `commit lints failed:` line; empty if none.

    The runner echoes `== <name>` for every check it runs, so matching a name
    anywhere in the output cannot tell a failed check from one that passed.
    '''
    match = re.search(r'^commit lints failed: (.*)$', result.stderr, re.MULTILINE)
    return set(match.group(1).split()) if match else set()


def restricted_path(tmp_path, broken_uv=False):
    '''A PATH directory holding git and bash, and no uv unless broken_uv.

    With broken_uv the directory also holds a uv that prints UV_NOISE then UV_REASON,
    indented, to stderr and exits 1, so `command -v uv` finds it and running it fails.
    '''
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    for tool in ('git', 'bash'):
        (bindir / tool).symlink_to(shutil.which(tool))
    if broken_uv:
        uv = bindir / 'uv'
        uv.write_text(f"#!/bin/sh\necho {UV_NOISE!r} >&2\necho {'  ' + UV_REASON!r} >&2\nexit 1\n")
        uv.chmod(0o755)
    return str(bindir)


@pytest.fixture
def clone(tmp_path):
    dst = tmp_path / 'repo'
    subprocess.run(['git', 'clone', '--quiet', '--no-checkout', str(REPO), str(dst)],
                   check=True, env=clean_env())
    git(dst, 'checkout', '--quiet', head(REPO))
    for rel in (RUNNER, HOOK):
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dst / rel)
    git(dst, 'config', 'user.name', 'lint-test')
    git(dst, 'config', 'user.email', 'lint-test@example.invalid')
    git(dst, 'config', 'core.hooksPath', 'build/githooks')
    return dst


def test_clean_env_hides_the_users_default_excludes(tmp_path, monkeypatch):
    home = tmp_path / 'home'
    (home / '.config' / 'git').mkdir(parents=True)
    (home / '.config' / 'git' / 'ignore').write_text('build/\n')
    monkeypatch.setenv('HOME', str(home))
    monkeypatch.delenv('XDG_CONFIG_HOME', raising=False)   # git falls back to $HOME/.config/git/ignore only then
    repo = tmp_path / 'repo'
    git(tmp_path, 'init', '--quiet', str(repo))
    (repo / 'build').mkdir()
    (repo / 'build' / 'a.py').write_text('')
    assert git(repo, 'status', '--porcelain', '--untracked-files=all').stdout.split() == ['??', 'build/a.py']


def test_runner_and_hook_are_executable():
    assert os.access(REPO / RUNNER, os.X_OK)
    assert os.access(REPO / HOOK, os.X_OK)


def test_runner_and_hook_are_committed_executable():
    # git silently skips a hook without the executable bit, and the check above
    # sees only the working-tree mode, not the one that gets committed.
    for rel in (RUNNER, HOOK):
        listing = git(REPO, 'ls-files', '-s', '--', str(rel)).stdout
        assert listing, f'{rel} is not tracked'
        assert listing.split()[0] == '100755', listing


def test_clean_commit_passes(clone):
    before = head(clone)
    result = commit(clone, '--allow-empty', '-m', 'clean')
    assert result.returncode == 0, result.stdout + result.stderr
    assert head(clone) != before
    assert 'commit lints passed' in result.stderr, result.stderr


def test_frontmatter_violation_is_refused(clone):
    skill = clone / 'skills' / 'explore-data' / 'SKILL.md'
    text = skill.read_text()
    # The description is a folded `>` block: replace its indented continuation lines
    # too, or they are left orphaned and the frontmatter stops parsing as YAML.
    skill.write_text(re.sub(r'^description:.*(?:\n[ \t]+.*)*', 'description: ""', text,
                            count=1, flags=re.MULTILINE))
    before = head(clone)
    result = commit(clone, '-am', 'bad frontmatter')
    assert result.returncode != 0
    assert head(clone) == before
    assert 'check_frontmatter' in failed_names(result), result.stderr
    # The empty-description finding itself, not another frontmatter failure.
    assert 'skills/explore-data/SKILL.md: missing description' in result.stderr, result.stderr


def test_runtimes_hand_edit_is_refused(clone):
    target = clone / GENERATED
    target.write_text(target.read_text() + '\nhand edit\n')
    before = head(clone)
    result = commit(clone, '-am', 'hand edit')
    assert result.returncode != 0
    assert head(clone) == before
    assert 'sync_runtime_assets' in failed_names(result), result.stderr


def test_misplaced_drift_citation_is_refused(clone):
    '''The seventh lint is the drift tool's: a citation after a script's first
    line of code is a violation (drift spec R5).'''
    script = clone / 'build' / 'smoke_test.py'
    script.write_text(script.read_text() + '#' + ' cc-guide: hooks.events @2.1.219\n')
    git(clone, 'add', 'build/smoke_test.py')
    before = head(clone)
    result = commit(clone, '-m', 'misplaced citation')
    assert result.returncode != 0
    assert failed_names(result) == {'cc_guide_lint'}, result.stderr
    assert head(clone) == before


def test_late_critical_section_is_refused(clone):
    '''With no compaction-window waiver for brainstorming, the conformance
    check itself refuses a Red Flags section moved past the compaction window.'''
    skill = clone / 'skills' / 'brainstorming' / 'SKILL.md'
    text = skill.read_text()
    start = text.index('\n## Red Flags\n') + 1
    end = text.index('\n## ', start) + 1
    filler = '\n'.join(['Filler paragraph that pushes the moved section past the window.'] * 400)
    skill.write_text(text[:start] + text[end:] + '\n' + filler + '\n\n' + text[start:end])
    before = head(clone)
    result = commit(clone, '-am', 'late red flags')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'check_conformance'}, result.stderr
    assert "heading '## Red Flags' starts past the" in result.stdout + result.stderr, result.stderr


def test_stale_version_citation_is_refused(clone):
    skill = clone / 'skills' / 'recommend-visualization' / 'SKILL.md'
    skill.write_text(skill.read_text() + 'Verified on Polars 0.1.\n')
    before = head(clone)
    result = commit(clone, '-am', 'stale citation')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert 'versions_check' in failed_names(result), result.stderr
    assert 'Polars 0.1' in result.stdout + result.stderr, result.stderr


def test_unregistered_suite_is_refused(clone):
    '''The ninth lint keeps build/suites.toml complete: a first test file in a
    directory that no suite contains needs a [[suite]] entry before it can be committed.'''
    assert 'tools/scan' not in (clone / 'build' / 'suites.toml').read_text()
    test = clone / 'tools' / 'scan' / 'test_scan.py'
    test.parent.mkdir(parents=True)
    test.write_text('def test_scan():\n    assert True\n')
    git(clone, 'add', 'tools/scan/test_scan.py')
    before = head(clone)
    result = commit(clone, '-m', 'unregistered suite')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'suite_registry'}, result.stderr
    assert ('tools/scan: holds pytest files, but no suite in build/suites.toml '
            'contains it') in result.stderr, result.stderr


def test_broken_reference_link_is_refused(clone):
    '''The eighth lint resolves relative links in skill Markdown: a link written for
    SKILL.md breaks when its text moves into references/ (plan 71's four links).'''
    ref = clone / 'skills' / 'subagent-driven-development' / 'references' / 'fix-loop.md'
    ref.write_text(ref.read_text() + '\nUse [the re-review prompt](re-review-prompt.md).\n')
    before = head(clone)
    result = commit(clone, '-am', 'broken link')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'check_links'}, result.stderr
    assert ("skills/subagent-driven-development/references/fix-loop.md:" in result.stdout + result.stderr
            and "broken link 're-review-prompt.md'" in result.stdout + result.stderr), result.stderr


def test_drifted_reviewer_block_is_refused(clone):
    '''The eleventh lint fails a commit when one reviewer copy of the shared block drifts.'''
    template = clone / 'skills' / 'subagent-driven-development' / 'task-reviewer-prompt.md'
    template.write_text(template.read_text().replace('There is no third grade.', 'There is no third grade, usually.', 1))
    before = head(clone)
    result = commit(clone, '-am', 'drifted block')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'reviewer_block'}, result.stderr
    assert 'skills/subagent-driven-development/task-reviewer-prompt.md' in result.stdout + result.stderr


def test_unmarked_deferral_is_refused(clone):
    '''The twelfth lint fails a commit that adds a completed document holding a deferral
    sentence with no marker, since build/deferral_baseline.txt does not list the file.'''
    doc = clone / 'specs' / 'completed' / 'x.md'
    doc.write_text(PLAN_4 + '\n', encoding='utf-8')
    git(clone, 'add', 'specs/completed/x.md')
    before = head(clone)
    result = commit(clone, '-m', 'unmarked deferral')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'deferral_lint'}, result.stderr
    assert 'specs/completed/x.md:1: ' in result.stdout + result.stderr, result.stdout + result.stderr


def test_bare_helper_reference_is_refused(clone):
    '''The thirteenth lint fails a commit when a skill names a helper by a bare scripts/ path.'''
    ref = clone / 'skills' / 'subagent-driven-development' / 'references' / 'batching.md'
    ref.write_text(ref.read_text() + '\nRun `scripts/task-brief PLAN_FILE N` first.\n')
    before = head(clone)
    result = commit(clone, '-am', 'bare helper reference')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'helper_paths'}, result.stderr
    assert 'skills/subagent-driven-development/references/batching.md:' in result.stdout + result.stderr


def test_missing_reference_toc_is_refused(clone):
    '''The fourteenth lint fails a commit that adds a references/ file over 100 lines,
    with 2 or more ## headings, and no ## Contents list of them.'''
    ref = clone / 'skills' / 'clean-code' / 'references' / 'long.md'
    body = ['# Long reference', '']
    for heading in ('First', 'Second', 'Third'):
        body += [f'## {heading}', ''] + [f'{heading} line {n}.' for n in range(37)] + ['']
    ref.write_text('\n'.join(body[:120]) + '\n')
    assert len(ref.read_text().splitlines()) == 120
    git(clone, 'add', 'skills/clean-code/references/long.md')
    before = head(clone)
    result = commit(clone, '-m', 'reference with no contents')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'reference_tocs'}, result.stderr
    assert 'skills/clean-code/references/long.md: 120 lines and 3 ## headings' in result.stdout + result.stderr


def test_plan_without_outline_is_refused(clone):
    '''The fifteenth lint fails a commit that adds a plan above 127 with a task and no ## Outline.'''
    plan = clone / 'specs' / 'plans' / '128-x.md'
    plan.write_text('# Plan 128\n\n### Task 1: Do it\n\nBody.\n')
    git(clone, 'add', 'specs/plans/128-x.md')
    before = head(clone)
    result = commit(clone, '-m', 'plan with no outline')
    assert result.returncode != 0, result.stderr
    assert head(clone) == before
    assert failed_names(result) == {'plan_check'}, result.stderr


def test_plans_at_or_below_the_cutoff_are_not_checked(clone):
    '''The plan_check lint reads only plans above id 127: ids 126 and 127 may lack an Outline.'''
    for name in ('126-x.md', '127-x.md'):
        (clone / 'specs' / 'plans' / name).write_text('# Plan\n\n### Task 1: Do it\n\nBody.\n')
        git(clone, 'add', f'specs/plans/{name}')
    before = head(clone)
    result = commit(clone, '-m', 'old plans with no outline')
    assert result.returncode == 0, result.stdout + result.stderr
    assert head(clone) != before
    assert failed_names(result) == set(), result.stderr
    assert '== plan_check' in result.stderr, result.stderr


def test_hook_fails_open_without_uv(clone, tmp_path):
    env = clean_env(PATH=restricted_path(tmp_path))
    before = head(clone)
    result = commit(clone, '--allow-empty', '-m', 'no uv', env=env)
    assert result.returncode == 0, result.stderr
    assert head(clone) != before
    assert 'commit lints skipped' in result.stderr


def test_hook_fails_open_when_uv_cannot_run(clone, tmp_path):
    env = clean_env(PATH=restricted_path(tmp_path, broken_uv=True))
    before = head(clone)
    result = commit(clone, '--allow-empty', '-m', 'broken uv', env=env)
    assert result.returncode == 0, result.stderr
    assert head(clone) != before
    assert 'commit lints skipped' in result.stderr
    assert 'uv cannot run here' in result.stderr, result.stderr
    # The skip names why: uv's last stderr line, trimmed, not the lines before it.
    assert f'({UV_REASON})' in result.stderr, result.stderr
    assert UV_NOISE not in result.stderr, result.stderr


def test_runner_fails_closed_without_uv(clone, tmp_path):
    env = clean_env(PATH=restricted_path(tmp_path))
    result = subprocess.run(['bash', str(clone / RUNNER)], cwd=clone,
                            capture_output=True, text=True, env=env)
    assert result.returncode != 0
    assert failed_names(result) == CHECKS, result.stderr


WORKFLOW = REPO / '.github' / 'workflows' / 'lints.yml'
PINNED = re.compile(r'^[\w.-]+/[\w.-]+@[0-9a-f]{40}$')


def workflow():
    return yaml.safe_load(WORKFLOW.read_text())


def test_workflow_triggers_and_permissions():
    wf = workflow()
    on = wf.get('on', wf.get(True))  # YAML 1.1 reads a bare `on` key as True
    assert set(on) == {'push', 'pull_request'}
    assert on['push']['branches'] == ['main']
    assert wf['permissions'] == {'contents': 'read'}


def test_workflow_pins_actions_and_runs_the_runner():
    steps = [step for job in workflow()['jobs'].values() for step in job['steps']]
    uses = [step['uses'] for step in steps if 'uses' in step]
    assert uses and all(PINNED.match(u) for u in uses), uses
    assert any(step.get('run') == f'bash {RUNNER}' for step in steps)


def test_workflow_bounds_the_job_and_drops_checkout_credentials():
    jobs = workflow()['jobs'].values()
    assert jobs and all(job.get('timeout-minutes') for job in jobs)
    checkouts = [step for job in jobs for step in job['steps']
                 if step.get('uses', '').startswith('actions/checkout@')]
    assert checkouts, 'no actions/checkout step'
    assert all(step.get('with', {}).get('persist-credentials') is False
               for step in checkouts), checkouts


DRIFT_WORKFLOW = REPO / '.github' / 'workflows' / 'versions-drift.yml'
GUIDE_WORKFLOW = REPO / '.github' / 'workflows' / 'cc-guide-drift.yml'
SCAN_WORKFLOW = REPO / '.github' / 'workflows' / 'skill-scan.yml'
SCHEDULED_WORKFLOWS = pytest.mark.parametrize('path', [DRIFT_WORKFLOW, GUIDE_WORKFLOW], ids=lambda path: path.name)
# One minute, one hour, any day of the month, any month and one day of the week.
WEEKLY_CRON = re.compile(r'[0-5]?\d ([01]?\d|2[0-3]) \* \* [0-6]')


def drift_workflow(path=DRIFT_WORKFLOW):
    return yaml.safe_load(path.read_text())


def test_lints_workflow_takes_the_interpreter_from_python_version():
    text = WORKFLOW.read_text()
    assert 'python-version' not in text and 'UV_PYTHON' not in text


@SCHEDULED_WORKFLOWS
def test_drift_workflow_triggers_and_permissions(path):
    wf = drift_workflow(path)
    on = wf.get('on', wf.get(True))
    assert set(on) == {'schedule', 'workflow_dispatch'}
    assert len(on['schedule']) == 1 and on['schedule'][0]['cron']
    assert wf['permissions'] == {'contents': 'read'}


@SCHEDULED_WORKFLOWS
def test_drift_workflow_pins_actions_bounds_the_job_and_matches_lints(path):
    jobs = drift_workflow(path)['jobs'].values()
    steps = [step for job in jobs for step in job['steps']]
    uses = [step['uses'] for step in steps if 'uses' in step]
    assert uses and all(PINNED.match(u) for u in uses), uses
    assert set(uses) == {step['uses'] for job in workflow()['jobs'].values() for step in job['steps']
                         if 'uses' in step}
    assert all(job.get('timeout-minutes') for job in jobs)
    checkouts = [step for step in steps if step.get('uses', '').startswith('actions/checkout@')]
    assert checkouts and all(step.get('with', {}).get('persist-credentials') is False for step in checkouts)


def test_drift_workflow_changes_nothing():
    text = DRIFT_WORKFLOW.read_text()
    assert not re.search(r'git (commit|push)|gh (issue|pr)|issues:|pull-requests:', text)


def test_versions_drift_summarizes_the_report_file_after_any_outcome():
    """The summary holds the drift report file, so a timeout that kills the drift step still leaves
    every finished pass: the drift step writes the file and a later always() step appends it."""
    jobs = drift_workflow()['jobs'].values()
    for job in jobs:
        steps = job['steps']
        drifts = [i for i, step in enumerate(steps) if 'build/versions.py drift' in step.get('run', '')]
        assert len(drifts) == 1, steps
        drift_step = steps[drifts[0]]
        assert '--report "$RUNNER_TEMP/drift.md"' in drift_step['run']
        assert 'GITHUB_STEP_SUMMARY' not in drift_step['run']
        assert drift_step['timeout-minutes'] < job['timeout-minutes']
        later = [step for step in steps[drifts[0] + 1:] if step.get('if') == 'always()'
                 and '$RUNNER_TEMP/drift.md' in step.get('run', '') and '>> "$GITHUB_STEP_SUMMARY"' in step['run']]
        assert later, steps
        # No report file: checkout or setup failed, or load() raised before the header save. The guard keeps
        # the summary step from failing the job on a missing file.
        assert all(re.search(r'-f "\$RUNNER_TEMP/drift\.md".*cat "\$RUNNER_TEMP/drift\.md"', step['run'], re.S)
                   for step in later), later


@pytest.mark.parametrize('path', [DRIFT_WORKFLOW, GUIDE_WORKFLOW, SCAN_WORKFLOW], ids=lambda path: path.name)
def test_scheduled_workflows_set_no_job_permissions(path):
    """Only the workflow-level read-only permission applies, so no job can widen it."""
    assert all('permissions' not in job for job in drift_workflow(path)['jobs'].values())


@SCHEDULED_WORKFLOWS
def test_scheduled_workflows_run_weekly(path):
    wf = drift_workflow(path)
    on = wf.get('on', wf.get(True))
    crons = [entry['cron'] for entry in on['schedule']]
    assert crons and all(WEEKLY_CRON.fullmatch(cron) for cron in crons), crons


def test_a_piped_run_sets_pipefail_before_its_first_pipe():
    piped = 0
    for path in sorted((REPO / '.github' / 'workflows').glob('*.yml')):
        for job in drift_workflow(path)['jobs'].values():
            for step in job['steps']:
                lines = step.get('run', '').splitlines()
                pipes = [i for i, line in enumerate(lines) if ' | ' in line]
                if not pipes:
                    continue
                piped += 1
                assert any('set -o pipefail' in line for line in lines[:pipes[0]]), (path.name, step['run'])
    assert piped, 'no workflow step pipes, so this test would pass empty'


def test_versions_drift_fetches_full_history_and_keeps_tmp_off_slash_tmp():
    steps = [step for job in drift_workflow()['jobs'].values() for step in job['steps']]
    checkouts = [step for step in steps if step.get('uses', '').startswith('actions/checkout@')]
    assert checkouts and all(step['with']['fetch-depth'] == 0 for step in checkouts)
    drifts = [step for step in steps if 'build/versions.py drift' in step.get('run', '')]
    assert drifts and all(step['env']['TMPDIR'] == '/var/tmp' for step in drifts)


def test_guide_drift_workflow_checks_the_checkout_and_changes_nothing():
    '''The weekly guide check reads the checked-out tree, so it needs no local
    main branch, and it fails the job when check reports something due. Only
    check's unindented summary lines go to the step summary: the per-block
    lines run to hundreds and stay in the job log.'''
    text = GUIDE_WORKFLOW.read_text()
    runs = [step['run'] for job in drift_workflow(GUIDE_WORKFLOW)['jobs'].values() for step in job['steps']
            if 'run' in step]
    assert any('build/cc_guide/cli.py check --worktree' in run and 'pipefail' in run for run in runs), runs
    assert any('GITHUB_STEP_SUMMARY' in run and "grep -v '^  '" in run for run in runs), runs
    assert '--hook' not in text, 'check --hook prints nothing, which would leave the log and the summary empty'
    assert not re.search(r'git (commit|push)|gh (issue|pr)|issues:|pull-requests:', text)


SCAN_WRAPPER = Path('build/skill_scan.sh')
SCAN_RUN = 'bash build/skill_scan.sh --format summary'
SCAN_PIN = 'cisco-ai-skill-scanner==2.3.2'
# The one scanner flag set per run, written as parts: `versions.py check` refuses an interpreter
# flag spelled with a version in this directory, and the wrapper must read the version from
# .python-version instead.
PYTHON_FLAG = '--' + 'python'
# Each of these switches on an analyzer that sends skill text to a service or to an LLM.
SCAN_FORBIDDEN_FLAGS = ('--use-llm', '--use-virustotal', '--use-aidefense', '--enable-meta', '--use-osv',
                        '--adjudicate')
SCAN_FIXED_ARGS = ['scan-all', 'skills', '--recursive', '--policy', 'balanced', '--fail-on-severity', 'high']
# The scanner's 2.3.2 help lists many more flags than the six above. Each of these would turn on a
# non-static analyzer, send text to an endpoint, or change what the fixed arguments set, and the wrapper
# must refuse it. The first six are the forbidden ones.
SCAN_REFUSED_FLAGS = (*SCAN_FORBIDDEN_FLAGS, '--system-one-endpoint', '--llm-provider', '--llm-decompose',
                      '--use-behavioral', '--use-trigger', '--policy', '--fail-on-severity', '--custom-rules')
# The output and reporting options that the wrapper passes through, and the help flag.
SCAN_ALLOWED_FLAGS = ('--format', '--output', '--output-json', '--output-sarif', '--output-markdown',
                      '--output-html', '--output-table', '--detailed', '--render-markdown',
                      '--no-render-markdown', '--compact', '--verbose', '--help', '-h')


def run_skill_scan(tmp_path, *args, python_version='3.99\n', stub_exit=0, uv_toml='# stub\n', extra_env=None):
    '''Run a copy of the wrapper from a subfolder of a throwaway repository.

    A stub uv, first on PATH, records the working directory and the arguments it gets and
    exits with stub_exit. Returns the result, the repository, and what the stub recorded
    (None when it never ran). A python_version of None leaves .python-version out, and
    uv_toml is the text of the repository's uv.toml. extra_env adds variables to the wrapper's
    environment, and the stub writes the environment it sees to the record's env file.
    '''
    repo = tmp_path / 'repo'
    (repo / 'build').mkdir(parents=True)
    (repo / 'sub' / 'dir').mkdir(parents=True)
    shutil.copy2(REPO / SCAN_WRAPPER, repo / SCAN_WRAPPER)
    if python_version is not None:
        (repo / '.python-version').write_text(python_version)
    (repo / 'uv.toml').write_text(uv_toml)
    git(tmp_path, 'init', '--quiet', str(repo))
    stubs, record = tmp_path / 'stubs', tmp_path / 'record'
    stubs.mkdir()
    record.mkdir()
    uv = stubs / 'uv'
    uv.write_text('#!/bin/sh\npwd -P > "$STUB_RECORD/cwd"\nenv > "$STUB_RECORD/env"\n'
                  'printf \'%s\\n\' "$@" > "$STUB_RECORD/args"\nexit "$STUB_EXIT"\n')
    uv.chmod(0o755)
    env = clean_env(PATH=f"{stubs}{os.pathsep}{os.environ['PATH']}", STUB_RECORD=str(record),
                    STUB_EXIT=str(stub_exit), **(extra_env or {}))
    result = subprocess.run(['bash', str(repo / SCAN_WRAPPER), *args], cwd=repo / 'sub' / 'dir',
                            capture_output=True, text=True, env=env)
    ran = (record / 'args').exists()
    seen = ((record / 'cwd').read_text().strip(), (record / 'args').read_text().splitlines()) if ran else None
    return result, repo, seen


def test_skill_scan_workflow_triggers_and_permissions():
    wf = drift_workflow(SCAN_WORKFLOW)
    on = wf.get('on', wf.get(True))
    # D6: a pull_request trigger would fail every PR that touches skills/, so the scan runs weekly and on dispatch.
    assert set(on) == {'schedule', 'workflow_dispatch'}
    assert 'pull_request' not in on and 'pull_request_target' not in on
    assert len(on['schedule']) == 1 and on['schedule'][0]['cron']
    assert wf['permissions'] == {'contents': 'read'}


def test_skill_scan_workflow_runs_weekly():
    wf = drift_workflow(SCAN_WORKFLOW)
    on = wf.get('on', wf.get(True))
    crons = [entry['cron'] for entry in on['schedule']]
    assert crons and all(WEEKLY_CRON.fullmatch(cron) for cron in crons), crons


def test_skill_scan_workflow_pins_actions_and_bounds_the_job():
    text = SCAN_WORKFLOW.read_text()
    jobs = drift_workflow(SCAN_WORKFLOW)['jobs'].values()
    steps = [step for job in jobs for step in job['steps']]
    uses = [step['uses'] for step in steps if 'uses' in step]
    assert uses and all(PINNED.match(u) for u in uses), uses
    assert set(uses) == {step['uses'] for job in workflow()['jobs'].values() for step in job['steps']
                         if 'uses' in step}
    lines = re.findall(r'^\s*-?\s*uses:.*$', text, re.MULTILINE)
    assert len(lines) == len(uses) and all(re.search(r'@[0-9a-f]{40} # v\d', line) for line in lines), lines
    assert all(job.get('timeout-minutes') for job in jobs)
    checkouts = [step for step in steps if step.get('uses', '').startswith('actions/checkout@')]
    assert checkouts and all(step.get('with', {}).get('persist-credentials') is False for step in checkouts)
    assert [step['run'] for step in steps if 'run' in step] == [SCAN_RUN]


def test_skill_scan_pins_one_version_and_static_analyzers_only():
    text = (REPO / SCAN_WRAPPER).read_text()
    assert re.findall(r'^SCANNER_VERSION=(\S+)$', text, re.MULTILINE) == ['2.3.2']
    assert text.count('2.3.2') == 1, 'the version is spelled once, in the assignment'
    assert '--from "cisco-ai-skill-scanner==${SCANNER_VERSION}"' in text
    assert '--fail-on-severity high' in text
    assert [flag for flag in SCAN_FORBIDDEN_FLAGS if flag in text] == []


def test_skill_scan_wrapper_runs_from_the_repo_root_with_the_pinned_arguments(tmp_path):
    result, repo, seen = run_skill_scan(tmp_path, '--format', 'summary')
    assert result.returncode == 0, result.stderr
    cwd, args = seen
    assert cwd == str(repo.resolve())
    assert args == ['tool', 'run', '--config-file', 'uv.toml', PYTHON_FLAG, '3.99', '--from', SCAN_PIN, 'skill-scanner',
                    *SCAN_FIXED_ARGS, '--format', 'summary']


def test_skill_scan_wrapper_takes_the_freeze_date_from_uv_toml(tmp_path):
    '''uv tool run ignores a project's uv.toml, so a bare run would resolve the scanner's whole
    dependency tree, litellm included, with no freeze date. The wrapper names the file, and
    never spells the date: the repo's uv.toml is the one place that sets it.'''
    cutoff = 'exclude-newer = "2000-01-02T00:00:00Z"\n'
    _, _, seen = run_skill_scan(tmp_path, uv_toml=cutoff)
    cwd, args = seen
    assert '--config-file' in args, args
    named = args[args.index('--config-file') + 1]
    assert named == 'uv.toml', args
    assert (Path(cwd) / named).read_text() == cutoff
    assert not re.search(r'\d{4}-\d\d-\d\d', (REPO / SCAN_WRAPPER).read_text()), 'the wrapper must not spell a date'
    assert 'exclude-newer' in tomllib.loads((REPO / 'uv.toml').read_text())


def test_skill_scan_wrapper_passes_extra_arguments_after_the_fixed_ones(tmp_path):
    _, _, seen = run_skill_scan(tmp_path)
    assert seen[1][-len(SCAN_FIXED_ARGS):] == SCAN_FIXED_ARGS
    _, _, seen = run_skill_scan(tmp_path / 'b', '--format', 'a b', '')
    assert seen[1][-3:] == ['--format', 'a b', '']


# The variables that cisco-ai-skill-scanner 2.3.2 reads for a non-static analyzer: the ENABLE_
# toggles of its Config, and the keys and endpoints of the LLM, meta, System One, VirusTotal and
# AI Defense analyzers. In 2.3.2 each analyzer also needs its flag, which the wrapper refuses, so
# the wrapper clears them only so that no later version can turn one on from the environment.
SCAN_CLEARED_VARS = ('ENABLE_LLM_ANALYZER', 'ENABLE_BEHAVIORAL_ANALYZER', 'ENABLE_AIDEFENSE',
                     'SKILL_SCANNER_LLM_API_KEY', 'SKILL_SCANNER_LLM_BASE_URL', 'SKILL_SCANNER_LLM_MODEL',
                     'SKILL_SCANNER_META_LLM_API_KEY', 'SKILL_SCANNER_SYSTEM_ONE_API_KEY',
                     'VIRUSTOTAL_API_KEY', 'VIRUSTOTAL_UPLOAD_FILES', 'AI_DEFENSE_API_KEY', 'AI_DEFENSE_API_URL',
                     'ANTHROPIC_API_KEY', 'GEMINI_API_KEY')


def test_skill_scan_wrapper_clears_the_analyzer_variables(tmp_path):
    extra = {name: 'x' for name in SCAN_CLEARED_VARS} | {'SKILL_SCANNER_FUTURE_KEY': 'x', 'KEEP_ME': 'kept'}
    result, _, seen = run_skill_scan(tmp_path, extra_env=extra)
    assert result.returncode == 0, result.stderr
    names = {line.split('=', 1)[0] for line in (tmp_path / 'record' / 'env').read_text().splitlines() if '=' in line}
    assert sorted(names & {*SCAN_CLEARED_VARS, 'SKILL_SCANNER_FUTURE_KEY'}) == []
    assert 'KEEP_ME' in names


def assert_scan_refused(result, seen, flag):
    assert result.returncode == 2, (result.returncode, result.stderr)
    assert seen is None, 'the scanner must not run when the wrapper refuses an argument'
    assert result.stdout == ''
    assert len(result.stderr.strip().splitlines()) == 1, result.stderr
    assert flag in result.stderr, result.stderr


@pytest.mark.parametrize('flag', SCAN_REFUSED_FLAGS)
def test_skill_scan_wrapper_refuses_a_flag_that_is_not_an_output_option(tmp_path, flag):
    result, _, seen = run_skill_scan(tmp_path, flag)
    assert_scan_refused(result, seen, flag)


@pytest.mark.parametrize('arg', ['--use-llm=1', '--llm-provider=openai', '--adjudicate=true'])
def test_skill_scan_wrapper_refuses_the_flag_equals_value_form(tmp_path, arg):
    result, _, seen = run_skill_scan(tmp_path, arg)
    assert_scan_refused(result, seen, arg)


def test_skill_scan_wrapper_refuses_an_abbreviated_flag(tmp_path):
    # Argparse takes a unique prefix of a long flag by default, so --use-l could mean --use-llm.
    result, _, seen = run_skill_scan(tmp_path, '--use-l')
    assert_scan_refused(result, seen, '--use-l')


@pytest.mark.parametrize('args', [('--format', 'json', '--use-llm'), ('--output', '--use-llm'),
                                  ('--format=json', '--output', 'out.json', '--use-osv')],
                         ids=['after-an-output-option', 'as-an-option-value', 'after-several-arguments'])
def test_skill_scan_wrapper_refuses_a_flag_among_allowed_arguments(tmp_path, args):
    result, _, seen = run_skill_scan(tmp_path, *args)
    assert_scan_refused(result, seen, args[-1])


@pytest.mark.parametrize('arg', ['--', '-ofile', '-r'])
def test_skill_scan_wrapper_refuses_a_double_dash_and_a_short_flag(tmp_path, arg):
    result, _, seen = run_skill_scan(tmp_path, arg)
    assert_scan_refused(result, seen, arg)


@pytest.mark.parametrize('flag', SCAN_ALLOWED_FLAGS)
def test_skill_scan_wrapper_passes_each_output_option_through(tmp_path, flag):
    result, _, seen = run_skill_scan(tmp_path, flag)
    assert result.returncode == 0, result.stderr
    assert seen[1][-len(SCAN_FIXED_ARGS) - 1:] == [*SCAN_FIXED_ARGS, flag]


def test_skill_scan_wrapper_passes_the_flag_equals_value_form_of_an_output_option(tmp_path):
    _, _, seen = run_skill_scan(tmp_path, '--format=json', '--output', 'out=1.json')
    assert seen[1][-3:] == ['--format=json', '--output', 'out=1.json']


def test_skill_scan_wrapper_passes_the_scanners_exit_status_through(tmp_path):
    result, _, seen = run_skill_scan(tmp_path, stub_exit=7)
    assert seen is not None and result.returncode == 7


def test_skill_scan_wrapper_stops_without_a_python_version_file(tmp_path):
    result, _, seen = run_skill_scan(tmp_path, python_version=None)
    assert result.returncode != 0
    assert seen is None, 'uv must not run without the pinned interpreter'


def test_skill_scan_wrapper_is_committed_executable():
    # The index mode is the one that gets committed, and a chmod changes only the working tree.
    assert os.access(REPO / SCAN_WRAPPER, os.X_OK)
    listing = git(REPO, 'ls-files', '-s', '--', str(SCAN_WRAPPER)).stdout
    assert listing, f'{SCAN_WRAPPER} is not tracked'
    assert listing.split()[0] == '100755', listing


def test_skill_scan_stays_out_of_the_commit_lints():
    # A commit lint runs on every commit, in every clone, so it must not download the scanner.
    for path in (REPO / RUNNER, REPO / HOOK, WORKFLOW):
        assert 'skill_scan' not in path.read_text(), path
