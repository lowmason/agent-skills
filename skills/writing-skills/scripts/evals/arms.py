"""skills/writing-skills/scripts/evals/ arm materializer: turns an arm (a git ref or a patch) into skill text."""

import hashlib
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from suite import Arm, Suite

PATCH_ROOT = Path('/tmp')
SKILL_FILE = 'SKILL.md'
PATCH_HASH_LEN = 12
PATCH_TARGET = re.compile(r'^\+\+\+ b/(.+?)\s*$', re.MULTILINE)


class ArmError(Exception):
    pass


@dataclass(frozen=True)
class ArmText:
    arm: str
    commit: str
    files: dict[str, str]


def _git(repo: Path, *args: str, cwd: Path | None = None) -> str:
    cmd = ['git', '-C', str(cwd or repo), *args]
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise ArmError(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done.stdout


def _resolve(repo: Path, ref: str) -> str:
    return _git(repo, 'rev-parse', '--verify', f'{ref}^{{commit}}').strip()


def _read_paths(s: Suite) -> list[str]:
    paths = [SKILL_FILE]
    for case in s.cases:
        for path in case.reads:
            if path not in paths:
                paths.append(path)
    return paths


def _show(repo: Path, sha: str, repo_path: str) -> str:
    return _git(repo, 'show', f'{sha}:{repo_path}')


def _materialize_ref(s: Suite, arm: Arm, repo: Path) -> ArmText:
    sha = _resolve(repo, arm.ref)
    files = {}
    for path in _read_paths(s):
        try:
            files[path] = _show(repo, sha, f'skills/{s.skill}/{path}')
        except ArmError as err:
            raise ArmError(f'arm {arm.name} has no file {path} at {sha}: {err}') from err
    return ArmText(arm.name, sha, files)


def _inside_git(directory: Path) -> bool:
    done = subprocess.run(['git', '-C', str(directory), 'rev-parse', '--is-inside-work-tree'], capture_output=True, text=True)
    return done.returncode == 0


def _materialize_patch(s: Suite, arm: Arm, repo: Path) -> ArmText:
    sha = _resolve(repo, s.control.ref)
    patch_bytes = Path(arm.patch).read_bytes()
    prefix = f'skills/{s.skill}/'
    needed = {f'{prefix}{path}': path for path in _read_paths(s)}
    targets = PATCH_TARGET.findall(patch_bytes.decode())
    work = Path(tempfile.mkdtemp(prefix='evals-arm-', dir=PATCH_ROOT))
    try:
        if _inside_git(work):
            raise ArmError(f'patch scratch {work} is inside a git repository')
        for repo_path in [*needed, *(t for t in targets if t not in needed)]:
            try:
                text = _show(repo, sha, repo_path)
            except ArmError as err:
                if repo_path in needed:
                    raise ArmError(f'control has no file {needed[repo_path]} at {sha}: {err}') from err
                continue
            target = work / repo_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        _apply(work, Path(arm.patch).resolve())
        wanted = dict(needed)
        wanted.update({t: t[len(prefix):] for t in targets if t.startswith(prefix)})
        files = {}
        for repo_path, rel in wanted.items():
            target = work / repo_path
            if not target.is_file():
                raise ArmError(f'arm {arm.name} has no file {rel} after the patch')
            files[rel] = target.read_text()
    finally:
        shutil.rmtree(work, ignore_errors=True)
    digest = hashlib.sha256(patch_bytes).hexdigest()[:PATCH_HASH_LEN]
    return ArmText(arm.name, f'{sha}+{digest}', files)


def _apply(work: Path, patch: Path) -> None:
    done = subprocess.run(['git', 'apply', str(patch)], cwd=work, capture_output=True, text=True)
    if done.returncode != 0:
        raise ArmError(f'patch {patch.name} does not apply: {done.stderr.strip()}')


def materialize(s: Suite, arm: Arm, repo: Path) -> ArmText:
    repo = Path(repo)
    if arm.ref is not None:
        return _materialize_ref(s, arm, repo)
    return _materialize_patch(s, arm, repo)
