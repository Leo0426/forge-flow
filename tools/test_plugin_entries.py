"""Discovery failures must block the public skill verification command."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent


class PluginEntryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        for name in ['tools', 'skills', 'plugins', '.agents', '.claude-plugin']:
            shutil.copytree(SOURCE / name, self.root / name, ignore=shutil.ignore_patterns('__pycache__'))
        for name in ['README.md', 'LICENSE', 'THIRD_PARTY_NOTICES.md']:
            shutil.copy2(SOURCE / name, self.root / name)

    def check(self):
        return subprocess.run([sys.executable, str(self.root / 'tools/check_skills.py')],
                              capture_output=True, text=True, cwd=self.root)

    def test_valid_current_discovery_entries_pass(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_codex_entry_fails(self):
        path = self.root / 'plugins/forgeflow/.codex-plugin/plugin.json'
        data = json.loads(path.read_text())
        data['skills'] = './does-not-exist/'
        path.write_text(json.dumps(data))
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Codex plugin skills entry', result.stderr)

    def test_missing_marketplace_fails(self):
        (self.root / '.agents/plugins/marketplace.json').unlink()
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('marketplace.json', result.stderr)

    def test_invalid_marketplace_source_fails(self):
        for name, source in [('.agents/plugins/marketplace.json', {'source': 'local', 'path': './missing'}),
                             ('.claude-plugin/marketplace.json', {'source': 'github', 'repo': 'wrong/repo'})]:
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_text()
                data = json.loads(original)
                data['plugins'][0]['source'] = source
                path.write_text(json.dumps(data))
                self.assertNotEqual(self.check().returncode, 0)
                path.write_text(original)

    def test_invalid_names_and_shapes_fail(self):
        for name, key, value in [('plugins/forgeflow/.codex-plugin/plugin.json', 'name', 'wrong'),
                                 ('.claude-plugin/plugin.json', 'name', 'wrong'),
                                 ('.agents/plugins/marketplace.json', 'plugins', []),
                                 ('.claude-plugin/marketplace.json', 'name', 'wrong')]:
            with self.subTest(name=name, key=key):
                path = self.root / name
                original = path.read_text()
                data = json.loads(original)
                data[key] = value
                path.write_text(json.dumps(data))
                self.assertNotEqual(self.check().returncode, 0)
                path.write_text(original)


if __name__ == '__main__':
    unittest.main()
