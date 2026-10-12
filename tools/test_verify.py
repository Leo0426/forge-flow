"""Check unified gate failure propagation without recursively running tests."""
import io
import unittest
from contextlib import redirect_stderr
from subprocess import CompletedProcess
from unittest.mock import patch

import verify


class VerifyTests(unittest.TestCase):
    def test_each_failed_stage_blocks_success(self):
        for failed in range(3):
            with self.subTest(stage=failed), \
                 patch.object(verify.os, 'name', 'posix'), \
                 patch.object(verify.shutil, 'which', return_value='/bin/bash'), \
                 patch.object(verify.subprocess, 'run') as run, \
                 redirect_stderr(io.StringIO()):
                run.side_effect = [CompletedProcess([], 0)] * failed + [CompletedProcess([], 1)]
                self.assertEqual(verify.main(), 1)
                self.assertEqual(run.call_count, failed + 1)

    def test_missing_platform_support_fails(self):
        with patch.object(verify.shutil, 'which', return_value=None), \
             patch.object(verify.subprocess, 'run') as run, \
                 redirect_stderr(io.StringIO()):
            self.assertEqual(verify.main(), 1)
            run.assert_not_called()


if __name__ == '__main__':
    unittest.main()
