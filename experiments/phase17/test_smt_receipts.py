"""Phase 17C: receipt contract tests; mocked solver tests are not SMT evidence."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from verification.phase17 import smt


class TestSMTReceipts(unittest.TestCase):
    def invoke(self, root, exe, version="4.16.0", override=False, manifest=None):
        artifact = root / "verification" / "phase17" / "obligations.smt2"
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text(smt.smt_script(), encoding="utf-8")
        output = root / "out"
        def solver(args, **kwargs):
            if args[-1] == "--version":
                return subprocess.CompletedProcess(args, 0, f"Z3 version {version} - 64 bit\n", "")
            self.assertEqual(args, [exe, "-smt2", str(artifact)])
            return subprocess.CompletedProcess(args, 0, "\n".join(smt.EXPECTED.values()) + "\n", "")
        with patch.object(smt.shutil, "which", return_value=exe), patch.object(smt.subprocess, "run", side_effect=solver):
            smt.run(exe, artifact, output, allow_non_release_z3=override, manifest_path=manifest)
        return json.loads((output / "z3_receipt.json").read_text())

    def test_paths_and_reconstructible_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = self.invoke(root / "one", "/opt/a/z3")
            b = self.invoke(root / "two", "/opt/b/z3")
            self.assertEqual(a["evidence_sha256"], b["evidence_sha256"])
            self.assertEqual(a["evidence_sha256"], smt.evidence_digest(a["canonical_evidence"]))
            self.assertNotEqual(a["execution_metadata"]["invoked_command"], b["execution_metadata"]["invoked_command"])
            self.assertTrue(a["execution_metadata"]["release_compatible"])
            self.assertFalse(a["execution_metadata"]["release_authoritative"])

    def test_version_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                self.invoke(root / "bad", "/opt/z3", "4.13.3")
            local = self.invoke(root / "local", "/opt/z3", "4.13.3", True)
            self.assertFalse(local["execution_metadata"]["release_compatible"])
            self.assertTrue(local["execution_metadata"]["solver_version_mismatch"])
            base = self.invoke(root / "base", "/opt/z3")
            manifest = root / "manifest.json"
            manifest.write_bytes(smt.MANIFEST.read_bytes() + b"\n")
            changed = self.invoke(root / "changed", "/opt/z3", manifest=manifest)
            self.assertNotEqual(base["evidence_sha256"], changed["evidence_sha256"])
            data = json.loads(manifest.read_text())
            data["obligations"].pop(next(iter(smt.EXPECTED)))
            manifest.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                smt.check_manifest(manifest)

    def test_verified_source_change_changes_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = self.invoke(root / "base", "/opt/z3")
            changed_script = smt.smt_script() + "; qualified source revision\n"
            with patch.object(smt, "smt_script", return_value=changed_script):
                changed = self.invoke(root / "changed", "/opt/z3")
            self.assertNotEqual(base["source_sha256"], changed["source_sha256"])
            self.assertNotEqual(base["evidence_sha256"], changed["evidence_sha256"])

    def test_rejects_mutated_artifact_and_stale_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artifact = root / "obligations.smt2"
            artifact.write_text(smt.smt_script() + "; modified\n")
            out = root / "out"
            out.mkdir()
            receipt = out / "z3_receipt.json"
            receipt.write_text("{}")
            with self.assertRaises(ValueError):
                smt.run("z3", artifact, out)
            self.assertFalse(receipt.exists())

    def test_real_solver_if_present(self):
        import os
        if not smt.shutil.which("z3"):
            if os.environ.get("PHASE17_REQUIRE_TOOLS") == "1":
                self.fail("pinned Z3 missing")
            self.skipTest("Z3 unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipts = []
            for name in ("one", "two"):
                location = root / name
                location.mkdir()
                artifact = location / "obligations.smt2"
                artifact.write_text(smt.smt_script(), encoding="utf-8")
                smt.run("z3", artifact, location / "out")
                receipts.append(json.loads((location / "out" / "z3_receipt.json").read_text()))
            self.assertEqual(receipts[0]["evidence_sha256"], receipts[1]["evidence_sha256"])
