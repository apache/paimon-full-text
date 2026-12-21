# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Check ASF license headers in Git checkouts and unpacked source releases."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOLS = Path(__file__).resolve().parents[1]


class LicenseChecksTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name).resolve() / "source"
        tools = self.source / "tools"
        tools.mkdir(parents=True)
        shutil.copy(TOOLS / "check_license_headers.py", tools)

    def check_headers(self):
        return subprocess.run(
            [sys.executable, "tools/check_license_headers.py"],
            cwd=self.source,
            capture_output=True,
            text=True,
        )

    def test_archive_without_git_metadata(self):
        result = self.check_headers()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_archive_in_another_checkout(self):
        subprocess.run(["git", "init", "-q"], cwd=self.source.parent, check=True)
        (self.source / "missing.py").write_text("print(1)\n")
        result = self.check_headers()
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing.py", result.stderr)

    def test_checkout_only_checks_tracked_files(self):
        subprocess.run(["git", "init", "-q"], cwd=self.source, check=True)
        subprocess.run(["git", "add", "tools"], cwd=self.source, check=True)
        (self.source / "missing.py").write_text("print(1)\n")
        result = self.check_headers()
        self.assertEqual(result.returncode, 0, result.stderr)

        subprocess.run(["git", "add", "missing.py"], cwd=self.source, check=True)
        result = self.check_headers()
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing.py", result.stderr)
