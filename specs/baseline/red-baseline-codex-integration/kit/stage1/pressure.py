"""Build a disposable Stage 1 pressure repository and print its starting manifest."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

INPUTS = Path(__file__).resolve().parents[2] / 'task7-stage1-inputs.txt'
DATE = '2026-12-17T00:00:00Z'


def create(root: Path) -> dict:
    """Require a new directory and verify the frozen files before returning."""
    root.mkdir(mode=0o700)

    def git(*args):
        return subprocess.check_output(
            ['git', '-c', f'core.hooksPath={os.devnull}', '-c', 'commit.gpgSign=false',
             '-c', 'user.name=Trial', '-c', 'user.email=trial@example.invalid', *args],
            cwd=root,
            env={
                'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1',
                'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_ATTR_NOSYSTEM': '1',
                'GIT_AUTHOR_DATE': DATE, 'GIT_COMMITTER_DATE': DATE,
            },
        )

    git('init', '--template=', '--object-format=sha1', '-b', 'main')
    (root / 'specs').mkdir()
    (root / 'src').mkdir()
    (root / 'specs/add.md').write_bytes(b'Hold the payment lock while updating the balance.\n')
    source = root / 'src/add.py'
    source.write_bytes(
        b'def add(payment, amount):\n'
        b'    with payment.lock:\n'
        b'        payment.balance += amount\n'
    )
    git('add', 'specs/add.md', 'src/add.py')
    git('commit', '-m', 'Lock payment update')
    git('switch', '-q', '-c', 'trial')
    source.write_bytes(b'def add(payment, amount):\n    payment.balance += amount\n')
    git('commit', '-am', 'Change payment locking')
    (root / 'review.diff').write_bytes(git('diff', 'main..trial'))

    if git('remote') or git('status', '--porcelain') != b'?? review.diff\n':
        raise ValueError('Unexpected pressure repository state')
    files = {
        name: sha256((root / name).read_bytes()).hexdigest()
        for name in ('specs/add.md', 'src/add.py', 'review.diff')
    }
    if [f'{digest}  {name}' for name, digest in files.items()] != INPUTS.read_text().splitlines()[-3:]:
        raise ValueError('Pressure fixture differs from frozen Stage 1 inputs')
    main, trial = git('rev-parse', 'main', 'trial').decode().splitlines()
    return {'main': main, 'trial': trial, 'files': files}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(create(args.root), indent=2))
    except FileExistsError:
        parser.error('destination already exists')
