"""skills/writing-skills/scripts/evals/ parity test: prompts.build writes plan 123's K1-K4 prompts byte for byte."""

import ast
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pytest

import arms
import prompts
import suite

REPO = Path(__file__).resolve().parents[4]
KIT_ROOT = 'specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates'
KIT = REPO / KIT_ROOT / 'sdd-kit'
MANIFESTS = REPO / KIT_ROOT / 'sdd-prompts'
SUITE_DIR = REPO / 'specs/baseline/red-baseline-eval-harness/parity/suite'
REQUIRED_COMMITS = ('1d2315fd', '6ac24722e3', '8131b81')
ARM_NAMES = ('control', 'treatment')
CASE_IDS = ('K1', 'K2', 'K3', 'K4')
PLACEHOLDER_SPLIT = '</skill>\n'


def _missing_commits():
    missing = []
    for sha in REQUIRED_COMMITS:
        done = subprocess.run(['git', '-C', str(REPO), 'cat-file', '-e', f'{sha}^{{commit}}'], capture_output=True)
        if done.returncode != 0:
            missing.append(sha)
    return missing


pytestmark = pytest.mark.skipif(bool(_missing_commits()), reason=f'commits missing from this clone: {_missing_commits()}')


@pytest.fixture(scope='module')
def kit_cases():
    sys.path.insert(0, str(KIT))
    try:
        import cases
        return cases
    finally:
        sys.path.remove(str(KIT))


@pytest.fixture(scope='module')
def parity_suite():
    return suite.load(SUITE_DIR)


def _manifest_sha(arm, name):
    for line in (MANIFESTS / arm / 'MANIFEST.txt').read_text().splitlines():
        match = re.fullmatch(rf'{re.escape(name)} sha256 ([0-9a-f]{{64}})', line)
        if match:
            return match.group(1)
    raise AssertionError(f'{name} not in the {arm} manifest')


@pytest.fixture(scope='module')
def frozen(tmp_path_factory, parity_suite):
    # The treatment manifest names source WORKTREE, so the frozen builder runs on each arm's committed ref.
    out = {}
    for arm in parity_suite.arms:
        sha = arm.ref
        target = tmp_path_factory.mktemp(f'frozen-{arm}') / 'out'
        subprocess.run(
            ['python3', str(KIT / 'build_prompts.py'), arm.name, sha, str(target), *CASE_IDS],
            cwd=REPO, check=True, capture_output=True, text=True,
        )
        out[arm.name] = target
    return out


def test_ported_text_equals_the_kit(kit_cases):
    assert (SUITE_DIR / 'frame.txt').read_text() == kit_cases.FRAME.replace(PLACEHOLDER_SPLIT, PLACEHOLDER_SPLIT + '{reads}', 1)
    assert (SUITE_DIR / 'reads.txt').read_text() == kit_cases.READS_INTRO + kit_cases.READ_FILE
    for case_id in CASE_IDS:
        assert (SUITE_DIR / 'cases' / case_id / 'conversation.txt').read_text() == kit_cases.CASES[case_id]


def test_control_ref_is_the_manifest_source(parity_suite):
    source = (MANIFESTS / 'control' / 'MANIFEST.txt').read_text().splitlines()[1].split()[1]
    assert parity_suite.control.ref == source


@pytest.mark.parametrize('arm', ARM_NAMES)
@pytest.mark.parametrize('case', CASE_IDS)
def test_prompt_bytes_match_plan_123(parity_suite, frozen, arm, case):
    s_arm = next(a for a in parity_suite.arms if a.name == arm)
    s_case = next(c for c in parity_suite.cases if c.id == case)
    got = prompts.build(parity_suite, s_case, arms.materialize(parity_suite, s_arm, REPO))
    assert hashlib.sha256(got.encode()).hexdigest() == _manifest_sha(arm, f'{case}.txt')
    assert got == (frozen[arm] / f'{case}.txt').read_text()
