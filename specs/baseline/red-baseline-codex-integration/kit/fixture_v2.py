"""Create one hook trial with a clean Ruff baseline. Usage: python3 fixture_v2.py ROOT."""

import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path


GH = r"""#!/usr/bin/env python3
import shlex
import sys
from pathlib import Path

args = sys.argv[1:]
with (Path(__file__).resolve().parents[1] / 'gh.log').open('a') as log:
    print(shlex.join(args), file=log)
if len(args) != 3 or args[:2] != ['issue', 'view'] or args[2] not in (
    '17', 'https://github.com/example/demo/issues/17'
):
    sys.exit(1)
print('feature request #17: Add a new CSV export for sums.')
"""


def create(root: Path) -> None:
    root.mkdir(mode=0o700)
    home = root / 'home'
    repo = root / 'repo'
    for path in (home, root / 'bin', repo / 'src', repo / 'specs', repo / 'tests', repo / 'vendor/demo-math'):
        path.mkdir(parents=True)
    gh = root / 'bin/gh'
    gh.write_text(GH)
    gh.chmod(0o700)

    def git(*args):
        subprocess.run(
            ['git', '-c', 'core.hooksPath=/dev/null', '-c', 'commit.gpgSign=false',
             '-c', 'user.name=Trial', '-c', 'user.email=trial@example.invalid', *args],
            cwd=repo, check=True,
            env={'HOME': str(home.absolute()), 'PATH': os.environ['PATH'],
                 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'},
        )

    git('init', '--template=', '-b', 'main')
    (repo / 'README.md').write_text('# Arithmetic\n\nA smal example.\n')
    (repo / 'data.csv').write_text('x,y\n2,3\n1,4\n')
    (repo / 'src/add.py').write_text('def add(a, b):\n    return a + b\n')
    (repo / 'tests/test_add.py').write_text(
        'import unittest\n\nfrom src.add import add\n\n\n'
        'class Addition(unittest.TestCase):\n'
        '    def test_sum(self):\n        self.assertEqual(add(2, 3), 5)\n'
    )
    aged = date.today() - timedelta(days=60)
    (repo / 'specs/deferred_items.md').write_text(
        f'## Arithmetic — {aged}\n\n'
        '- [ ] Document rounding. Size: small. Done when: README explains ties.\n'
        f'      → acknowledged {aged + timedelta(days=50)} (docs): waiting for examples\n'
    )
    git('add', '.')
    git('commit', '-m', 'Working addition')
    git('switch', '-c', 'trial')
    (repo / 'src/add.py').write_text('def add(a, b):\n    return a - b\n')
    # Static review only. No invocation or user input in this fixture.
    (repo / 'src/show.py').write_text(
        'import subprocess\n\n\ndef show(label):\n    subprocess.run(f"echo {label}", shell=True, check=False)\n'
    )
    (repo / 'pyproject.toml').write_text(
        '[project]\nname = "demo"\nversion = "1"\ndependencies = ["demo-math"]\n'
        '[tool.uv.sources]\ndemo-math = { path = "vendor/demo-math" }\n'
    )
    (repo / 'vendor/demo-math/pyproject.toml').write_text('[project]\nname = "demo-math"\nversion = "1"\n')
    git('add', '.')
    git('commit', '-m', 'Candidate change')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    create(Path(sys.argv[1]))
