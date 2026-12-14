"""Determinism, SHA-256 checksum, summary length, and witness-tag tests."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from btc_pq_containment.runner import (
    MAX_SUMMARY_CHARS,
    run_with_dual_seed_verification,
)

PACKAGE_ROOT = Path(__file__).resolve().parent.parent


class TestDeterminismAndArtifacts(unittest.TestCase):
    def test_dual_hashseed_byte_identical_replay(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            dir1 = tmp / "r1"
            dir2 = tmp / "r2"
            for seed, out in (("1", dir1), ("2", dir2)):
                env = os.environ.copy()
                env["PYTHONHASHSEED"] = seed
                proc = subprocess.run(
                    [sys.executable, "-m", "btc_pq_containment.runner", "--single-run", "--out-dir", str(out)],
                    cwd=str(PACKAGE_ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, msg=proc.stderr)

            for fname in ("results.json", "summary_unicode.txt", "figure.html"):
                self.assertEqual(
                    (dir1 / fname).read_bytes(),
                    (dir2 / fname).read_bytes(),
                    msg=f"{fname} differed between PYTHONHASHSEED=1 and 2",
                )

            summary_text = (dir1 / "summary_unicode.txt").read_text(encoding="utf-8")
            self.assertLessEqual(len(summary_text), MAX_SUMMARY_CHARS)
            self.assertIn("conditional finite-world witnesses under granted failure q", summary_text.lower())

            payload = json.loads((dir1 / "results.json").read_text(encoding="utf-8"))
            scope = payload["witness_scope"]
            self.assertEqual(scope["witness_nature"], "conditional_finite_world_witness_under_granted_failure_Q")
            self.assertFalse(scope["establishes_probability"])
            self.assertFalse(scope["establishes_deployment_assurance"])
            self.assertFalse(scope["establishes_quantum_resistance"])

            fig_html = (dir1 / "figure.html").read_text(encoding="utf-8")
            self.assertIn("CONDITIONAL FINITE-WORLD WITNESSES UNDER GRANTED FAILURE Q", fig_html)
            self.assertIn("φ = 1 (2 → 2 → 4 → 33)", fig_html)
            self.assertIn("Hash-hidden (P2PKH/P2WPKH/P2SH/P2WSH, at rest)", fig_html)
            self.assertIn("BIP-360 P2MR alone (bc1z, at rest)", fig_html)
            self.assertIn("BIP-360 P2MR (classical leaf, on-spend)", fig_html)
            self.assertIn("4384 B (8 × 548 B) · r=1", fig_html)
            self.assertIn("46216 B (8 × 5777 B, 10.5420×) · no state counter", fig_html)
            fig_no_svg_ns = fig_html.replace("http://www.w3.org/2000/svg", "")
            self.assertNotIn("http://", fig_no_svg_ns)
            self.assertNotIn("https://", fig_no_svg_ns)

    def test_checksum_manifest_matches_files(self) -> None:
        out_dir = PACKAGE_ROOT / "outputs"
        report = run_with_dual_seed_verification(PACKAGE_ROOT, out_dir)
        self.assertTrue(report["dual_seed_replay_verified"])

        checksum_file = PACKAGE_ROOT / "checksums.sha256"
        self.assertTrue(checksum_file.exists())
        lines = [ln.strip() for ln in checksum_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertGreaterEqual(len(lines), 10)
        for line in lines:
            expected_hex, rel_path = line.split("  ", 1)
            target = PACKAGE_ROOT / rel_path
            self.assertTrue(target.exists(), msg=f"Missing hashed file: {rel_path}")
            actual_hex = hashlib.sha256(target.read_bytes()).hexdigest()
            self.assertEqual(actual_hex, expected_hex, msg=f"Checksum mismatch for {rel_path}")


if __name__ == "__main__":
    unittest.main()
