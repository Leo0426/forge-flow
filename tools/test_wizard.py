"""Exercise wizard helpers and a synthetic stage body in isolation.

Only synthetic, non-secret input is used. No browser, environment-file writer,
or GitHub helper is invoked.
"""

import errno
import os
from pathlib import Path
import pty
import select
import subprocess
import tempfile
import time
import unittest


TEMPLATE = Path(__file__).resolve().parents[1] / "skills/engineering/wizard/template.sh"


class WizardHelpersTest(unittest.TestCase):
    def run_helper(self, body, typed=None):
        library = TEMPLATE.read_text().split("# STAGES:", 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "helper.sh"
            script.write_text(library + "\n" + body + "\n")
            master, slave = pty.openpty()
            process = subprocess.Popen(
                ["bash", str(script)], stdin=slave, stdout=slave, stderr=slave,
                cwd=directory, env={"PATH": "/usr/bin:/bin", "TERM": "dumb"},
            )
            os.close(slave)
            output = b""
            deadline = time.monotonic() + 5
            sent = False
            try:
                while time.monotonic() < deadline:
                    if select.select([master], [], [], 0.05)[0]:
                        try:
                            chunk = os.read(master, 8192)
                        except OSError as error:
                            if error.errno == errno.EIO:
                                break
                            raise
                        if not chunk:
                            break
                        output += chunk
                    if typed is not None and not sent and "请输入值： ".encode("utf-8") in output:
                        os.write(master, typed)
                        sent = True
                    if process.poll() is not None:
                        # Drain any bytes written immediately before exit.
                        continue
                else:
                    self.fail("helper timed out: " + repr(output))
                return process.wait(timeout=1), output
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait()
                os.close(master)

    def test_clear_falls_back_when_tput_fails(self):
        status, output = self.run_helper(
            'tput() { return 1; }\n_clear\nprintf "CLEARED"'
        )
        self.assertEqual(status, 0, output)
        self.assertIn(b"\x1b[2J\x1b[3J\x1b[H", output)
        self.assertIn(b"CLEARED", output)

    def test_visible_input_supports_readline_editing(self):
        status, output = self.run_helper(
            'ask SAMPLE "请输入值："\n_capture_load SAMPLE\n'
            'printf "RESULT=<%s>" "$_WIZARD_CAPTURED_VALUE"',
            b"ac\x02b\n",  # Ctrl-B moves left before inserting b.
        )
        self.assertEqual(status, 0, output)
        self.assertIn(b"RESULT=<abc>", output)

    def test_eof_exits_instead_of_retrying_forever(self):
        status, output = self.run_helper('ask SAMPLE "请输入值："', b"\x04")
        self.assertNotEqual(status, 0, output)
        self.assertIn("交互输入已结束".encode("utf-8"), output)

    def test_capture_does_not_create_a_named_variable(self):
        status, output = self.run_helper(
            'ask SAMPLE "请输入值："\n'
            '[[ ! ${SAMPLE+x} ]]\n_capture_load SAMPLE\n'
            'printf "RESULT=<%s>" "$_WIZARD_CAPTURED_VALUE"',
            b"synthetic-input\n",
        )
        self.assertEqual(status, 0, output)
        self.assertIn(b"RESULT=<synthetic-input>", output)

    def test_stages_survive_script_edit_while_waiting(self):
        # Retain the real template's function envelope and invocation. Replace
        # every stage with a harmless handshake and a marker, never real setup.
        prefix, opening, stages = TEMPLATE.read_text().partition("run_wizard() {\n")
        self.assertTrue(opening, "template must parse stages before running them")
        _, closing, invocation = stages.rpartition("\n}\n")
        self.assertTrue(closing)
        # Exceed Bash's file buffer so the unwrapped control must read from
        # disk again after the handshake. Replacement preserves byte offsets.
        body = ('printf "READY\\n"\nread -r signal\n'
                + "# padding\n" * 10000 + 'printf "ORIGINAL\\n"\n')
        sources = {
            "wrapped": prefix + opening + body + closing + invocation,
            "unwrapped_control": prefix + body,
        }
        for name, source in sources.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                script = Path(directory) / "synthetic.sh"
                script.write_text(source)
                process = subprocess.Popen(
                    ["bash", str(script)], stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    cwd=directory, env={"PATH": "/usr/bin:/bin", "TERM": "dumb"},
                )
                try:
                    self.assertTrue(select.select([process.stdout], [], [], 5)[0])
                    self.assertEqual(process.stdout.readline(), b"READY\n")
                    mutated = source.replace('printf "ORIGINAL\\n"', 'printf "MUTATED!\\n"')
                    self.assertNotEqual(source, mutated)
                    self.assertEqual(len(source), len(mutated))
                    script.write_text(mutated)
                    self.assertEqual(script.read_text(), mutated)
                    output, errors = process.communicate(b"continue\n", timeout=5)
                    self.assertEqual(process.returncode, 0, errors)
                    expected = b"ORIGINAL\n" if name == "wrapped" else b"MUTATED!\n"
                    self.assertEqual(output, expected)
                finally:
                    if process.poll() is None:
                        process.kill()
                    process.communicate()


if __name__ == "__main__":
    unittest.main()
