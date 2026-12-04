# SPDX-License-Identifier: Apache-2.0
"""Offline unit tests for xavier-forall manifest & pre-public license audit gate."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "bin" / "xavier-forall"


def load_cli_module():
    loader = importlib.machinery.SourceFileLoader("xavier_forall_cli", str(CLI))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class TestXavierForall(unittest.TestCase):
    def test_repos_toml_valid(self) -> None:
        with (ROOT / "repos.toml").open("rb") as fh:
            data = tomllib.load(fh)
        self.assertEqual(data["meta"]["default_license"], "Apache-2.0")
        repo_ids = {r["id"] for r in data["repos"]}
        self.assertTrue(
            {
                "xavier-forall",
                "xavier-dev",
                "xavier-os",
                "volta-forever",
                "nvdriver",
                "TensorFold",
                "xavier-nvml",
                "xcufile",
                "xavier-tools",
                "xavier-lite",
            }
            <= repo_ids
        )
        split_ids = {s["id"] for s in data["planned_splitouts"]}
        self.assertEqual(split_ids, {"xavier-nvml", "xcufile", "xavier-tools", "xavier-lite"})
        for r in data["repos"]:
            self.assertEqual(r["visibility"], "public")
        for s in data["planned_splitouts"]:
            self.assertEqual(s["gate_status"], "published-public-audited")

    def test_format_pr_lines_and_parser(self) -> None:
        mod = load_cli_module()
        self.assertEqual(mod.format_pr_lines([]), ["  (none)"])
        lines = mod.format_pr_lines(
            [
                {
                    "number": 385,
                    "title": "platform driver",
                    "isDraft": False,
                    "mergeable": "MERGEABLE",
                    "headRefOid": "8fe45f5f1234",
                },
                {
                    "number": 455,
                    "title": "docs bringup",
                    "isDraft": True,
                    "mergeable": "CONFLICTING",
                    "headRefOid": "478b0c54abcd",
                },
            ]
        )
        self.assertEqual(len(lines), 2)
        self.assertIn("#385", lines[0])
        self.assertIn("[READY]", lines[0])
        self.assertIn("8fe45f5f", lines[0])
        self.assertIn("[DRAFT]", lines[1])

        parser = mod.build_parser()
        self.assertEqual(parser.parse_args(["audit-all"]).cmd, "audit-all")
        self.assertEqual(parser.parse_args(["verify-driver"]).cmd, "verify-driver")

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

    def test_coverage_doc_exists_and_has_backlog_sections(self) -> None:
        cov = (ROOT / "COVERAGE.md").read_text(encoding="utf-8")
        for heading in (
            "## 1. Repository Overview",
            "## 4. Open-Source Rust GPU Driver (`nvdriver`) Coverage",
            "## 5. Actionable Backlog",
            "### Done / Live-Verified",
            "### Needs Fix / Known Caveats",
            "### Needs Implementation (Next Milestones)",
        ):
            self.assertIn(heading, cov)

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
