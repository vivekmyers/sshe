import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


SSHE = Path(__file__).resolve().parents[1] / 'sshe'
FIXTURE_VALUE = "fixture-not-a-secret's value"


class SsheTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.home = root / 'client'
        self.home.mkdir()
        remote = root / 'server'
        remote.mkdir()
        self.ssh = root / 'ssh'
        self.env = {
            'HOME': str(self.home),
            'PATH': str(root) + os.pathsep + os.environ['PATH'],
            'TERM': 'dumb',
            'LC_ALL': 'C',
            'FIXTURE_PYTHON': sys.executable,
            'FIXTURE_REMOTE_HOME': str(remote),
        }
        self.fake_ssh('exit 97\n')

    def fake_ssh(self, body):
        self.ssh.write_text('#!/bin/sh\n' + body)
        self.ssh.chmod(0o700)

    def run_sshe(self, *args):
        return subprocess.run(
            [str(SSHE), *args], env=self.env, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=20,
        )

    def test_help_never_loads_config_or_invokes_ssh(self):
        (self.home / '.sshrc').write_text('error {fixture config must not be read}\n')
        process = self.run_sshe('--help')
        self.assertEqual(process.returncode, 0, process)
        self.assertIn('Usage: sshe', process.stdout)
        self.assertEqual(process.stderr, '')

    def test_missing_destination(self):
        process = self.run_sshe()
        self.assertNotEqual(process.returncode, 0, process)
        self.assertIn('usage: sshe', process.stderr)

    def test_ssh_passthrough_preserves_arguments_and_status(self):
        self.fake_ssh('printf "<%s>\\n" "$@"; exit 19\n')
        process = self.run_sshe('-G', '-o', 'HostName=example.invalid', 'alias')
        self.assertEqual(process.returncode, 19, process)
        self.assertEqual(process.stdout.splitlines(), ['<-G>', '<-o>', '<HostName=example.invalid>', '<alias>'])
        self.assertEqual(process.stderr, '')

    def fake_bootstrap_ssh(self):
        # Run the real bootstrap on a local PTY without inheriting client exports.
        self.fake_ssh('test "$#" -eq 2 && test "$1" = fixture || exit 98\n'
                      'exec env -i HOME="$FIXTURE_REMOTE_HOME" SHELL=/bin/sh '
                      'PATH="$PATH" /bin/sh -c "$2"\n')

    def test_command_gets_selected_export_and_returns_its_status(self):
        self.fake_bootstrap_ssh()
        self.env['SSHE_FIXTURE'] = FIXTURE_VALUE
        (self.home / '.sshrc').write_text('export SSHE_FIXTURE\n')
        process = self.run_sshe(
            'fixture', 'test "$SSHE_FIXTURE" = ' + shlex.quote(FIXTURE_VALUE)
            + ' || exit 99; printf "fixture-command-ok\\n"; exit 23',
        )
        self.assertEqual(process.returncode, 23, process)
        self.assertEqual(process.stdout.splitlines(), ['fixture-command-ok'])
        self.assertEqual(process.stderr, '')

    def test_missing_export_warns_and_skips_only_that_variable(self):
        self.fake_bootstrap_ssh()
        self.env['SSHE_EMPTY'] = ''
        (self.home / '.sshrc').write_text(
            'export SSHE_EMPTY\n'
            'export SSHE_MISSING\n'
            'export SSHE_EXPLICIT_EMPTY=\n'
            'export SSHE_AFTER=fixture-export-sentinel\n'
        )
        process = self.run_sshe(
            'fixture',
            'test -z "${SSHE_MISSING+set}" || exit 91; '
            'test -z "${SSHE_EMPTY-unset}" || exit 92; '
            'test -z "${SSHE_EXPLICIT_EMPTY-unset}" || exit 93; '
            'test "$SSHE_AFTER" = fixture-export-sentinel || exit 94; '
            'printf "fixture-command-ok\\n"; exit 23',
        )
        self.assertEqual(process.returncode, 23, process)
        self.assertEqual(process.stdout.splitlines(), ['fixture-command-ok'])
        self.assertRegex(process.stderr, r'(?i)^sshe: warning: .*SSHE_MISSING.*$')
        self.assertNotIn('fixture-export-sentinel', process.stderr)

    def test_diagnostics_do_not_dump_config_payload_or_command(self):
        self.env['SSHE_FIXTURE'] = 'fixture-export-sentinel'
        (self.home / '.sshrc').write_text('export SSHE_FIXTURE\n')
        process = self.run_sshe('+v', 'fixture', 'fixture-command-sentinel')
        self.assertEqual(process.returncode, 97, process)
        self.assertNotIn('fixture-export-sentinel', process.stdout + process.stderr)
        self.assertNotIn('fixture-command-sentinel', process.stdout + process.stderr)


if __name__ == '__main__':
    if not shutil.which('expect'):
        sys.exit('tests require Expect linked with Tcl 8.6 or newer')
    unittest.main()
