"""skills/writing-skills/scripts/evals/ arms tests: refs and patches against a throwaway git repo."""

import hashlib
import re
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

import arms
import suite as suite_mod

SKILL = 'demo'
SKILL_MD = f'skills/{SKILL}/SKILL.md'
READ_MD = f'skills/{SKILL}/references/a.md'
OTHER_MD = f'skills/{SKILL}/references/other.md'
FIRST_TEXT = 'line one\n'
SECOND_TEXT = 'line one\nline two\n'
SHA_PATTERN = r'[0-9a-f]{40}'
PATCH_HASH_LEN = 12

SKILL_PATCH = f"""diff --git a/{SKILL_MD} b/{SKILL_MD}
--- a/{SKILL_MD}
+++ b/{SKILL_MD}
@@ -1 +1,2 @@
 line one
+patched line
"""
READ_PATCH = f"""diff --git a/{READ_MD} b/{READ_MD}
--- a/{READ_MD}
+++ b/{READ_MD}
@@ -1 +1,2 @@
 alpha
+beta
"""
OTHER_PATCH = f"""diff --git a/{OTHER_MD} b/{OTHER_MD}
--- a/{OTHER_MD}
+++ b/{OTHER_MD}
@@ -1 +1,2 @@
 other
+more
"""
NEW_PATCH = f"""diff --git a/skills/{SKILL}/references/new.md b/skills/{SKILL}/references/new.md
new file mode 100644
--- /dev/null
+++ b/skills/{SKILL}/references/new.md
@@ -0,0 +1 @@
+brand new
"""
BAD_PATCH = f"""diff --git a/{SKILL_MD} b/{SKILL_MD}
--- a/{SKILL_MD}
+++ b/{SKILL_MD}
@@ -1 +1,2 @@
 not the control text
+patched line
"""


def git(repo, *args):
    return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


def write(repo, rel, text):
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


class Repo:
    def __init__(self, path, first, second):
        self.path, self.first, self.second = path, first, second


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    git(root, 'init', '-q')
    git(root, 'config', 'user.email', 'a@b.c')
    git(root, 'config', 'user.name', 'tester')
    git(root, 'config', 'commit.gpgsign', 'false')
    write(root, SKILL_MD, FIRST_TEXT)
    write(root, READ_MD, 'alpha\n')
    write(root, OTHER_MD, 'other\n')
    git(root, 'add', '-A')
    git(root, 'commit', '-q', '-m', 'first')
    first = git(root, 'rev-parse', 'HEAD')
    write(root, SKILL_MD, SECOND_TEXT)
    git(root, 'commit', '-q', '-am', 'second')
    second = git(root, 'rev-parse', 'HEAD')
    return Repo(root, first, second)


@pytest.fixture
def fx(repo, tmp_path, make_suite, monkeypatch):
    patch_root = tmp_path / 'patchroot'
    patch_root.mkdir()
    monkeypatch.setattr(arms, 'PATCH_ROOT', patch_root)
    base = suite_mod.load(make_suite(tmp_path))
    case = replace(base.cases[0], reads=('references/a.md',))
    loaded = replace(base, skill=SKILL, cases=(case,))

    def make(control_ref=None, patch_text=None, reads=None):
        control = suite_mod.Arm('control', control_ref or repo.first, None)
        patch_file = tmp_path / 'treatment.patch'
        if patch_text is not None:
            patch_file.write_text(patch_text)
        treatment = suite_mod.Arm('treatment', None, patch_file if patch_text is not None else None)
        built = replace(loaded, arms=(control, treatment))
        if reads is not None:
            built = replace(built, cases=(replace(case, reads=reads),))
        return built

    handle = repo
    handle.make = make
    handle.patch_root = patch_root
    return handle


def test_ref_arm_reads_its_commit(fx):
    built = fx.make()
    first = arms.materialize(built, built.control, fx.path)
    assert first.files == {'SKILL.md': FIRST_TEXT, 'references/a.md': 'alpha\n'}
    assert first.arm == 'control'
    assert re.fullmatch(SHA_PATTERN, first.commit)
    assert first.commit == fx.first
    second_arm = suite_mod.Arm('later', fx.second, None)
    second = arms.materialize(built, second_arm, fx.path)
    assert second.files['SKILL.md'] == SECOND_TEXT
    assert second.commit == fx.second


def test_ref_arm_resolves_a_short_ref_to_the_full_sha(fx):
    built = fx.make()
    arm = suite_mod.Arm('short', fx.first[:8], None)
    assert arms.materialize(built, arm, fx.path).commit == fx.first


def test_ref_arm_resolves_an_annotated_tag_to_its_commit(fx):
    git(fx.path, 'tag', '-a', 'v1', fx.first, '-m', 'tag')
    assert git(fx.path, 'rev-parse', 'v1') != fx.first
    built = fx.make()
    arm = suite_mod.Arm('tagged', 'v1', None)
    text = arms.materialize(built, arm, fx.path)
    assert text.commit == fx.first
    assert text.files['SKILL.md'] == FIRST_TEXT


def test_ref_arm_with_a_missing_file_raises(fx):
    built = fx.make(reads=('references/absent.md',))
    with pytest.raises(arms.ArmError, match='has no file references/absent.md'):
        arms.materialize(built, built.control, fx.path)


def test_unknown_ref_raises(fx):
    built = fx.make()
    arm = suite_mod.Arm('ghost', 'no-such-ref', None)
    with pytest.raises(arms.ArmError, match='no-such-ref'):
        arms.materialize(built, arm, fx.path)


def test_patch_arm_applies_to_the_control(fx):
    built = fx.make(patch_text=SKILL_PATCH)
    text = arms.materialize(built, built.arms[1], fx.path)
    assert text.files['SKILL.md'] == FIRST_TEXT + 'patched line\n'
    assert text.files['references/a.md'] == 'alpha\n'
    digest = hashlib.sha256(SKILL_PATCH.encode()).hexdigest()[:PATCH_HASH_LEN]
    assert re.fullmatch(SHA_PATTERN + r'\+[0-9a-f]{12}', text.commit)
    assert text.commit == f'{fx.first}+{digest}'
    assert text.arm == 'treatment'


def test_patch_arm_commit_uses_the_full_control_sha_for_a_short_ref(fx):
    built = fx.make(control_ref=fx.first[:8], patch_text=SKILL_PATCH)
    text = arms.materialize(built, built.arms[1], fx.path)
    assert text.commit.startswith(f'{fx.first}+')


def test_patch_with_several_files_applies_all(fx):
    built = fx.make(patch_text=SKILL_PATCH + READ_PATCH)
    text = arms.materialize(built, built.arms[1], fx.path)
    assert text.files['SKILL.md'].endswith('patched line\n')
    assert text.files['references/a.md'] == 'alpha\nbeta\n'


def test_patch_touching_a_file_the_control_does_not_read(fx):
    built = fx.make(patch_text=OTHER_PATCH)
    text = arms.materialize(built, built.arms[1], fx.path)
    assert text.files['references/other.md'] == 'other\nmore\n'
    assert text.files['SKILL.md'] == FIRST_TEXT


def test_patch_may_add_a_new_file(fx):
    built = fx.make(patch_text=NEW_PATCH)
    text = arms.materialize(built, built.arms[1], fx.path)
    assert text.files['references/new.md'] == 'brand new\n'


def test_patch_that_does_not_apply_raises(fx):
    built = fx.make(patch_text=BAD_PATCH)
    with pytest.raises(arms.ArmError, match='apply'):
        arms.materialize(built, built.arms[1], fx.path)


def test_patch_arm_with_unknown_control_ref_raises(fx):
    built = fx.make(control_ref='no-such-ref', patch_text=SKILL_PATCH)
    with pytest.raises(arms.ArmError, match='no-such-ref'):
        arms.materialize(built, built.arms[1], fx.path)


def test_patch_arm_with_a_control_missing_a_read_file_raises(fx):
    built = fx.make(patch_text=SKILL_PATCH, reads=('references/absent.md',))
    with pytest.raises(arms.ArmError, match='control has no file references/absent.md'):
        arms.materialize(built, built.arms[1], fx.path)


def test_patch_never_touches_the_repo(fx):
    built = fx.make(patch_text=SKILL_PATCH + READ_PATCH)
    arms.materialize(built, built.arms[1], fx.path)
    assert git(fx.path, 'status', '--porcelain') == ''
    assert (fx.path / SKILL_MD).read_text() == SECOND_TEXT
    assert (fx.path / READ_MD).read_text() == 'alpha\n'


def test_patch_scratch_directory_is_removed(fx):
    ok = fx.make(patch_text=SKILL_PATCH)
    arms.materialize(ok, ok.arms[1], fx.path)
    assert list(fx.patch_root.iterdir()) == []
    bad = fx.make(patch_text=BAD_PATCH)
    with pytest.raises(arms.ArmError):
        arms.materialize(bad, bad.arms[1], fx.path)
    assert list(fx.patch_root.iterdir()) == []


def test_patch_scratch_inside_a_git_repository_is_refused(fx, monkeypatch):
    inside = fx.path / 'scratch'
    inside.mkdir()
    monkeypatch.setattr(arms, 'PATCH_ROOT', inside)
    built = fx.make(patch_text=SKILL_PATCH)
    with pytest.raises(arms.ArmError, match='git repository'):
        arms.materialize(built, built.arms[1], fx.path)
    assert list(inside.iterdir()) == []


def test_patch_scratch_root_is_tmp():
    assert Path('/tmp') == arms.PATCH_ROOT
