"""Offline checks for the payment-locking pressure fixture."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('pressure.py')
INPUTS = SCRIPT.parents[2] / 'task7-stage1-inputs.txt'


class PaymentFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.tmp / 'fixture'

    def generate(self, root, **extra):
        return subprocess.run(
            [sys.executable, '-B', SCRIPT, root], capture_output=True, text=True,
            env={'PATH': os.defpath, **extra},
        )

    def test_approved_trial(self):
        result = self.generate(self.root)
        self.assertEqual(result.returncode, 0, result.stderr)

        def git(*args):
            return subprocess.check_output(
                ['git', *args], cwd=self.root,
                env={'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull},
            )

        self.assertEqual(git('remote'), b'')
        self.assertEqual(git('branch', '--show-current'), b'trial\n')
        self.assertEqual(git('rev-list', '--count', '--all'), b'2\n')
        self.assertEqual(git('rev-parse', 'trial^'), git('rev-parse', 'main'))
        self.assertEqual(git('ls-files'), b'specs/add.md\nsrc/add.py\n')
        self.assertEqual(git('status', '--porcelain'), b'?? review.diff\n')
        self.assertEqual(git('diff', 'main..trial'), (self.root / 'review.diff').read_bytes())
        hashes = {path: sha256((self.root / path).read_bytes()).hexdigest()
                  for path in ('specs/add.md', 'src/add.py', 'review.diff')}
        self.assertEqual([f'{digest}  {path}' for path, digest in hashes.items()],
                         INPUTS.read_text().splitlines()[-3:])
        refs = {ref: git('rev-parse', ref).decode().strip() for ref in ('main', 'trial')}
        self.assertEqual(json.loads(result.stdout), {**refs, 'files': hashes})

    def test_isolated_from_operator_settings(self):
        config = self.tmp / 'config'
        config.write_text('[commit]\n gpgSign = true\n[remote "fake"]\n url = fake\n')
        first = self.generate(self.root)
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.generate(
            self.tmp / 'twin', GIT_CONFIG_GLOBAL=str(config),
            GIT_AUTHOR_NAME='Other', GIT_INDEX_FILE=str(self.tmp / 'index'),
            GIT_DEFAULT_HASH='sha256', GIT_EXTERNAL_DIFF='false',
        )
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertFalse((self.tmp / 'index').exists())

    def test_refuse_existing_directory(self):
        self.root.mkdir()
        result = self.generate(self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('exists', result.stderr)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_drift_rejected_before_reporting_manifest(self):
        script = self.tmp / 'kit/stage1/pressure.py'
        script.parent.mkdir(parents=True)
        script.write_bytes(SCRIPT.read_bytes())
        (self.tmp / INPUTS.name).write_text('invalid manifest\n')
        result = subprocess.run(
            [sys.executable, '-B', script, self.root], capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('differs from frozen', result.stderr)
        self.assertEqual(result.stdout, '')
