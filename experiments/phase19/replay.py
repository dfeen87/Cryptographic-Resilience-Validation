"""Reproduce Phase 19 Track A (stdlib) and optional Track B (Phase 19A) verification."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def verify_hashes() -> None:
    sums_path = HERE / "SHA256SUMS.txt"
    require(sums_path.is_file(), "Missing experiments/phase19/SHA256SUMS.txt")
    entries: dict[str, str] = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel_path = line.split("  ", 1)
        require(rel_path not in entries, f"Duplicate manifest path: {rel_path}")
        target = (ROOT / rel_path).resolve()
        require(target.is_relative_to(HERE) and target.is_file(), f"Invalid manifest path: {rel_path}")
        require(sha256(target.read_bytes()).hexdigest() == digest, f"Digest mismatch: {rel_path}")
        entries[rel_path] = digest
    expected = {
        str(p.relative_to(ROOT))
        for p in HERE.rglob("*")
        if p.is_file() and p != sums_path and "__pycache__" not in p.parts
    }
    require(set(entries) == expected, "Manifest coverage mismatch in experiments/phase19/SHA256SUMS.txt")


def replay_track_a() -> dict[str, object]:
    checks_script = HERE / "phase19_appendix_checks.py"
    saved_path = HERE / "phase19_appendix_evidence.json"
    saved_bytes = saved_path.read_bytes()

    with TemporaryDirectory(prefix="crv-phase19-track-a-") as tmp:
        out1 = Path(tmp) / "run1.json"
        out2 = Path(tmp) / "run2.json"
        subprocess.run([sys.executable, "-I", str(checks_script), "--out", str(out1)], check=True, capture_output=True, text=True, timeout=120)
        subprocess.run([sys.executable, "-I", str(checks_script), "--out", str(out2)], check=True, capture_output=True, text=True, timeout=120)
        b1 = out1.read_bytes()
        b2 = out2.read_bytes()
        require(b1 == b2, "Track A consecutive runs are not byte-identical")
        require(b1 == saved_bytes, "Track A replay does not match phase19_appendix_evidence.json byte-for-byte")

    subprocess.run([sys.executable, "-I", str(checks_script), "--verify"], check=True, capture_output=True, text=True, timeout=120)
    data = json.loads(saved_bytes.decode("utf-8"))
    c = data["checks"]
    require(c["1_unit_deadline_profiles_exhaustive"]["three_way_agreements"] == 81, "81-profile agreement mismatch")
    require(c["1_unit_deadline_profiles_exhaustive"]["feasible"] == 27, "81-profile feasible count mismatch")
    require(c["1_unit_deadline_profiles_exhaustive"]["infeasible"] == 54, "81-profile infeasible count mismatch")
    require(c["2_weighted_interval_cuts_theorem_a9"]["mismatches"] == 0, "Weighted interval cuts mismatch")
    require(c["3_unit_release_windows"]["three_way_mismatches"] == 0, "Unit release windows mismatch")
    require(c["4_weight_slack_sufficiency_theorem_a10"]["edf_asc_violations"] == 0, "EDF-asc slack violation")
    require(c["4_weight_slack_sufficiency_theorem_a10"]["edf_desc_violations"] == 0, "EDF-desc slack violation")
    ce = c["5_indivisibility_edf_and_empty_window"]
    require(ce["CE1_integrality_gap"]["divisible_feasible"] and not ce["CE1_integrality_gap"]["indivisible_feasible"], "CE1 mismatch")
    require(ce["CE2_simultaneous_edf_failure"]["exhaustive_feasible_schedules"] == [[3, 1, 2, 1, 2, 2], [3, 2, 2, 1, 1, 2]], "CE2 mismatch")
    require(ce["empty_effective_window"]["rejected_as_infeasible"] is True, "Empty window mismatch")
    rat = c["6_exact_rational_witnesses"]
    require(rat["theorem_a5_counterexamples"]["case1_uniform_pair"]["C_val_wc"] == "1/2", "Theorem A.5 case1 mismatch")
    require(rat["theorem_a5_counterexamples"]["case2_gateway_flaw"]["C_val_wc"] == "3/10", "Theorem A.5 case2 mismatch")
    require(rat["theorem_a7_triangle_overlap"]["tau_star"] == "3/2" and rat["theorem_a7_triangle_overlap"]["nu_star"] == "3/2", "Theorem A.7 mismatch")
    require(rat["prop_a8_partial_distinguishability"]["exact_minimax"] == "2/3" and rat["prop_a8_partial_distinguishability"]["TV_bound"] == "7/10", "Prop A.8 mismatch")
    require(rat["prop_a11_static_vs_scenario_wise"]["coordinatewise_min_feasible"] is False, "Prop A.11 mismatch")
    require(rat["section_a10_exact_rationals"]["shared_root_cvar"]["value"] == "3/10", "Sec A.10 CVaR mismatch")
    require(rat["section_a10_exact_rationals"]["triangular_jitter_mixture"]["value"] == "53/450", "Sec A.10 mixture mismatch")
    print(f"Track A (stdlib): Table 19 checks reproduced byte-exact ({data['canonical_sha256']}).")
    return data


def replay_track_b() -> None:
    p19a_dir = HERE / "phase19a"
    run_script = p19a_dir / "run_phase19.py"
    diff_script = p19a_dir / "phase19_diff_verify.py"
    saved_path = p19a_dir / "evidence_phase19.json"
    saved_bytes = saved_path.read_bytes()

    with TemporaryDirectory(prefix="crv-phase19-track-b-") as tmp:
        out1 = Path(tmp) / "p19a_run1.json"
        out2 = Path(tmp) / "p19a_run2.json"
        subprocess.run([sys.executable, str(run_script), "--out", str(out1)], check=True, capture_output=True, text=True, timeout=300)
        subprocess.run([sys.executable, str(run_script), "--out", str(out2)], check=True, capture_output=True, text=True, timeout=300)
        b1 = out1.read_bytes()
        b2 = out2.read_bytes()
        require(b1 == b2, "Track B consecutive runs are not byte-identical")
        require(b1 == saved_bytes, "Track B replay does not match evidence_phase19.json byte-for-byte")

    res = subprocess.run([sys.executable, str(diff_script)], check=True, capture_output=True, text=True, timeout=300)
    print(res.stdout.strip())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--with-phase19a",
        action="store_true",
        help="Also replay and differentially verify Track B (requires numpy, scipy, networkx).",
    )
    args = parser.parse_args(argv)
    verify_hashes()
    replay_track_a()
    if args.with_phase19a:
        replay_track_b()
    print("Phase 19 replay passed; modeled qualification only, not Tier E7 or production custody assurance.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
