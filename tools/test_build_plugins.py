"""Exercise build failures in disposable repositories, never the live package."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import build_plugins

SOURCE = Path(__file__).resolve().parent.parent


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / 'repo'
        self.root.mkdir()
        shutil.copytree(SOURCE / 'tools', self.root / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        for path in ['LICENSE', 'THIRD_PARTY_NOTICES.md', '.claude-plugin/plugin.json', '.claude-plugin/marketplace.json']:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SOURCE / path, target)
        self.config_path = self.root / '.claude-plugin/plugin.json'
        self.config = json.loads(self.config_path.read_text())
        self.config['skills'] = ['./skills/engineering/example']
        self.save_config()
        self.skill = self.root / 'skills/engineering/example'
        (self.skill / 'agents').mkdir(parents=True)
        (self.skill / 'SKILL.md').write_text('---\nname: example\ndescription: Example behavior\n---\n# Example\n')
        (self.skill / 'agents/openai.yaml').write_text('interface:\n  display_name: "Example"\n  short_description: "An example behavior for build verification."\n')
        self.outputs = ['build/plugins/claude-code/forgeflow', 'build/plugins/codex', 'plugins/forgeflow']
        for rel in self.outputs:
            target = self.root / rel
            target.mkdir(parents=True)
            (target / 'previous.txt').write_text(rel)
        market = self.root / '.agents/plugins/marketplace.json'
        market.parent.mkdir(parents=True)
        market.write_text('{"previous": true}')

    def save_config(self):
        self.config_path.write_text(json.dumps(self.config))

    def run_build(self, root=None):
        return subprocess.run([sys.executable, str((root or self.root) / 'tools/build_plugins.py')],
                              cwd=self.root, capture_output=True, text=True)

    def output_bytes(self):
        roots = [self.root / rel for rel in self.outputs] + [self.root / '.agents/plugins']
        return {str(p.relative_to(self.root)): p.read_bytes()
                for root in roots for p in root.rglob('*') if p.is_file()}

    def test_duplicate_names_preserve_all_previous_outputs(self):
        other = self.root / 'skills/product/example'
        shutil.copytree(self.skill, other)
        self.config['skills'].append('./skills/product/example')
        self.save_config()
        before = self.output_bytes()
        result = self.run_build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('duplicate', result.stderr)
        self.assertEqual(self.output_bytes(), before)

    def test_invalid_source_paths_preserve_outputs(self):
        for relative in ['./skills/missing/example', './outside/example', './skills/engineering/example']:
            with self.subTest(path=relative):
                if relative == './outside/example':
                    shutil.copytree(self.skill, self.root / 'outside/example')
                elif relative == './skills/engineering/example':
                    (self.skill / 'SKILL.md').unlink()
                self.config['skills'] = [relative]
                self.save_config()
                before = self.output_bytes()
                result = self.run_build()
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.output_bytes(), before)

    def test_render_failure_preserves_all_previous_outputs(self):
        (self.skill / 'broken.md').write_bytes(b'\xff')
        before = self.output_bytes()
        result = self.run_build()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.output_bytes(), before)

    def test_staged_entry_validation_failure_preserves_outputs(self):
        path = self.root / '.claude-plugin/marketplace.json'
        data = json.loads(path.read_text())
        data['plugins'][0]['source']['repo'] = 'wrong/repository'
        path.write_text(json.dumps(data))
        before = self.output_bytes()
        result = self.run_build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('generated plugin entries invalid', result.stderr)
        self.assertEqual(self.output_bytes(), before)

    def test_publish_failure_restores_earlier_output(self):
        staged = self.root / 'staged'
        staged.mkdir()
        (staged / 'new.txt').write_text('new')
        second = self.root / 'second'
        second.mkdir()
        bad_parent = self.root / 'not-a-directory'
        bad_parent.write_text('keep')
        target = self.root / self.outputs[0]
        before = self.output_bytes()
        with self.assertRaises(OSError):
            build_plugins.publish_outputs([(staged, target), (second, bad_parent / 'output')], self.root / 'backups')
        self.assertEqual(self.output_bytes(), before)
        self.assertEqual((staged / 'new.txt').read_text(), 'new')

    def test_absolute_symlink_path_builds_complete_packages(self):
        alias = self.root.parent / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        result = self.run_build(alias)
        self.assertEqual(result.returncode, 0, result.stderr)
        for rel in ['build/plugins/claude-code/forgeflow/skills/engineering/example',
                    'plugins/forgeflow/skills/example', 'build/plugins/codex/plugins/forgeflow/skills/example']:
            self.assertEqual((self.root / rel / 'SKILL.md').read_text(), (self.skill / 'SKILL.md').read_text())
        for rel in self.outputs:
            self.assertFalse((self.root / rel / 'previous.txt').exists())
        self.assertEqual(json.loads((self.root / '.agents/plugins/marketplace.json').read_text())['name'], 'forgeflow')


if __name__ == '__main__':
    unittest.main()
