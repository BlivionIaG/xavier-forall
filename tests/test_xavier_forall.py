# SPDX-License-Identifier: Apache-2.0
"""Offline unit tests for xavier-forall manifest & pre-public license audit gate."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "bin" / "xavier-forall"


class TestXavierForall(unittest.TestCase):
    def test_repos_toml_valid(self) -> None:
        with (ROOT / "repos.toml").open("rb") as fh:
            data = tomllib.load(fh)
        self.assertEqual(data["meta"]["default_license"], "Apache-2.0")
        repo_ids = {r["id"] for r in data["repos"]}
        self.assertTrue({"xavier-forall", "xavier-dev", "xavier-os", "volta-forever", "nvdriver", "TensorFold"} <= repo_ids)
        split_ids = {s["id"] for s in data["planned_splitouts"]}
        self.assertEqual(split_ids, {"xavier-nvml", "xcufile", "xavier-tools", "xavier-lite"})

    def test_audit_passes_clean_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "LICENSE").write_text("Apache-2.0\n", encoding="utf-8")
            (repo / "tool.py").write_text("# SPDX-License-Identifier: Apache-2.0\nprint('ok')\n", encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(CLI), "audit-license", str(repo)],
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("AUDIT_LICENSE PASS", res.stdout)

    def test_audit_rejects_missing_spdx_deb_and_copied_notice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "bad.c").write_text("// Copied from " "NVID" "IA sources\nint x = 1;\n", encoding="utf-8")
            (repo / "blob.deb").write_bytes(b"not-allowed")
            res = subprocess.run(
                [sys.executable, "-B", str(CLI), "audit-license", str(repo)],
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertEqual(res.returncode, 1)
            self.assertIn("LICENSE", res.stdout)
            self.assertIn("MISSING_SPDX", res.stdout)
            self.assertIn("FORBIDDEN_ARTIFACT", res.stdout)
            self.assertIn("HYGIENE(copied_upstream_header)", res.stdout)


if __name__ == "__main__":
    unittest.main()
