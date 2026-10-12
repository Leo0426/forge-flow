"""Release notes and preflight regression tests; Git mutations are confined to disposable repositories."""
import io
from contextlib import redirect_stderr, redirect_stdout
import tempfile
import subprocess
from types import SimpleNamespace
import unittest
from pathlib import Path
from unittest.mock import patch

import release


class ReleaseTests(unittest.TestCase):
    def render(self, body, subjects=None):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'CHANGELOG.md'
            if body is not None:
                path.write_text(body)
            with patch.object(release, 'CHANGELOG', path):
                release.prepend_changelog('0.3.0', subjects or ['fallback commit'])
                first = path.read_text()
                release.prepend_changelog('0.3.1', ['next change'])
                second = path.read_text()
            return first, second

    def test_archives_curated_notes_once_and_preserves_history(self):
        history = '## v0.2.1 — old\n\n- historical\n'
        first, second = self.render('# Changelog\n\n## Unreleased\n\n### Added\n\n- curated\n\n' + history)
        self.assertNotIn('## Unreleased', first)
        self.assertNotIn('fallback commit', first)
        self.assertIn('### Added\n\n- curated', first)
        self.assertTrue(first.endswith(history))
        self.assertEqual(second.count('- curated'), 1)
        self.assertLess(second.index('## v0.3.1'), second.index('## v0.3.0'))

    def test_legacy_changelog_uses_commits(self):
        history = '## v0.2.1 — old\n\n- historical\n'
        first, _ = self.render('# Changelog\n\n' + history)
        self.assertIn('- fallback commit', first)
        self.assertTrue(first.endswith(history))

    def test_empty_unreleased_uses_commits(self):
        first, _ = self.render('# Changelog\n\n## Unreleased\n\n## v0.2.1\n- old\n')
        self.assertNotIn('## Unreleased', first)
        self.assertIn('- fallback commit', first)

    def test_missing_file(self):
        first, _ = self.render(None)
        self.assertTrue(first.startswith('# Changelog\n\n## v0.3.0'))
        self.assertIn('- fallback commit', first)

    def test_failed_verification_prevents_all_release_mutations(self):
        with patch('sys.argv', ['release.py', 'patch']), \
             patch.object(release, 'check_clean_tree'), \
             patch.object(release.subprocess, 'run') as run, \
             patch.object(release, 'write_version') as version, \
             patch.object(release, 'prepend_changelog') as changelog, \
             redirect_stderr(io.StringIO()):
            run.return_value.returncode = 1
            with self.assertRaises(SystemExit):
                release.main()
            version.assert_not_called()
            changelog.assert_not_called()
            self.assertEqual(run.call_count, 1)
            self.assertTrue(str(run.call_args.args[0][-1]).endswith('verify.py'))


    def test_explicit_version_must_increase_numerically(self):
        for target in ('0.2.1', '0.2.0', '0.1.99'):
            with self.subTest(target=target), self.assertRaises(SystemExit):
                release.next_version('0.2.1', target)
        self.assertEqual(release.next_version('0.9.9', '0.10.0'), '0.10.0')
        self.assertEqual(release.next_version('0.2.1', 'patch'), '0.2.2')

    def test_rejected_targets_leave_release_untouched(self):
        for target, tag_status in [('0.2.1', 1), ('0.1.0', 1), ('0.3.0', 0), ('0.3.0', 128)]:
            with self.subTest(target=target, tag_status=tag_status), \
                 patch('sys.argv', ['release.py', target]), \
                 patch.object(release, 'check_clean_tree'), \
                 patch.object(release, 'PLUGIN_JSON') as manifest, \
                 patch.object(release.subprocess, 'run') as process, \
                 patch.object(release, 'write_version') as version, \
                 patch.object(release, 'prepend_changelog') as changelog, \
                 redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                manifest.read_text.return_value = '{"version": "0.2.1"}'
                process.side_effect = [SimpleNamespace(returncode=0),
                                      SimpleNamespace(returncode=tag_status, stderr='tag lookup failed')]
                with self.assertRaises(SystemExit):
                    release.main()
                version.assert_not_called()
                changelog.assert_not_called()
                for call in process.call_args_list:
                    self.assertNotIn('commit', call.args[0])
                    self.assertNotIn('build_plugins.py', str(call.args[0]))

    def test_dry_run_checks_target_without_writing(self):
        with patch('sys.argv', ['release.py', '0.3.0', '--dry-run']), \
             patch.object(release, 'check_clean_tree'), \
             patch.object(release, 'PLUGIN_JSON') as manifest, \
             patch.object(release.subprocess, 'run') as process, \
             patch.object(release, 'commits_since_last_tag', return_value=('v0.2.1', ['change'])), \
             patch.object(release, 'write_version') as version, \
             patch.object(release, 'prepend_changelog') as changelog, \
             redirect_stdout(io.StringIO()):
            manifest.read_text.return_value = '{"version": "0.2.1"}'
            process.side_effect = [SimpleNamespace(returncode=0), SimpleNamespace(returncode=1, stderr='')]
            release.main()
            self.assertEqual(process.call_args.args[0], ['git', 'show-ref', '--verify', '--quiet', 'refs/tags/v0.3.0'])
            version.assert_not_called()
            changelog.assert_not_called()

    def test_target_tag_check_with_real_git(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.run(['git', *args], cwd=root, check=True, capture_output=True)
            git('init', '-q')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '--allow-empty', '-qm', 'initial')
            git('tag', 'v0.3.0')
            with patch.object(release, 'ROOT', root):
                errors = []
                release.check_target_tag('0.3.0', errors)
                self.assertTrue(errors)
                errors = []
                release.check_target_tag('0.3.1', errors)
                self.assertEqual(errors, [])


if __name__ == '__main__':
    unittest.main()
