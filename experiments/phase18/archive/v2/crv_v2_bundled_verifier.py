#!/usr/bin/env python3
"""
CRV Phase 17C — Independent Zero-Dependency Python 3 Verifier (v2.0)
Independently re-implements CRVKernel, re-validates all 6 real-kernel mutation witnesses
(NEVER trusting exported 'killed' flags), re-executes all 14 differential vectors,
validates Monte Carlo config & mulberry32 parity, and checks canonical SHA-256 receipts.

Usage: python3 crv_diff_verify.py crv_phase17c_evidence.json
"""
import hashlib, json, math, sys
from itertools import combinations

ROOT_INFRA = ["HSM_VENDOR", "CLOUD_KMS", "ADMIN_CA", "FIRMWARE_BUILD", "RECOVERY_OPS", "SIGNING_GATEWAY"]
STRAND_B_SIGNERS = ["B1", "B2", "B3"]
MAX_SAFE_INT = 9007199254740991

def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def is_nonneg_safe_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= MAX_SAFE_INT

def validate_inputs(state, tx):
    errors = []
    if not is_nonneg_safe_int(tx.get("txWatermark")) or not is_nonneg_safe_int(state.get("lastAcceptedWatermark")):
        errors.append("INVALID_WATERMARK_DOMAIN")
    if not is_nonneg_safe_int(state.get("ledgerEpoch")) or not is_nonneg_safe_int(tx.get("txEpoch")) or not is_nonneg_safe_int(state.get("lastAcceptedEpoch")):
        errors.append("INVALID_EPOCH_DOMAIN")
    if not is_nonneg_safe_int(state.get("n")) or not is_nonneg_safe_int(state.get("f")) or not is_nonneg_safe_int(tx.get("strandAApprovals")):
        errors.append("INVALID_QUORUM_DOMAIN")
    if not all(is_nonneg_safe_int(state.get(k)) for k in ("deltaCsv", "tauDetect", "tauSign", "tauMempool")):
        errors.append("INVALID_TIMING_DOMAIN")
    amt = tx.get("amountSats")
    if not isinstance(amt, int) or isinstance(amt, bool) or amt < 1 or amt > 2100000000000000:
        errors.append("INVALID_AMOUNT_SATS")
    return len(errors) == 0, errors

def bfs_closure(edges, direct):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    visited = set(direct)
    q = list(visited)
    while q:
        cur = q.pop(0)
        for nxt in adj.get(cur, []):
            if nxt not in visited:
                visited.add(nxt)
                q.append(nxt)
    return sorted(visited)

def classify_l1(key_exposed, crqc_active):
    if not key_exposed and not crqc_active:
        return "L1_UNEXPOSED_CLASSICAL_BASELINE"
    if not key_exposed and crqc_active:
        return "L1_UNEXPOSED_UNDER_ACTIVE_CRQC"
    if key_exposed and not crqc_active:
        return "L1_EXPOSED_LATENT_QUANTUM_RISK"
    return "L1_CONSENSUS_BYPASS_POSSIBLE"

def compute_min_cut(state, mode):
    edges = state["edges"]
    base = state.get("directCompromised", [])
    timing_ok = all(is_nonneg_safe_int(state.get(k)) for k in ("deltaCsv", "tauDetect", "tauSign", "tauMempool"))
    claw_safe = timing_ok and (state["tauDetect"] + state["tauSign"] + state["tauMempool"] < state["deltaCsv"])

    def is_broken(extra):
        eff = set(bfs_closure(edges, list(base) + list(extra)))
        c_eff = sum(1 for i in range(1, state["n"] + 1) if f"A{i}" in eff) if is_nonneg_safe_int(state.get("n")) else 0
        gw_comp = "SIGNING_GATEWAY" in eff
        b_comp = sum(1 for b in STRAND_B_SIGNERS if b in eff)
        norm_broken = (not is_nonneg_safe_int(state.get("n")) or not is_nonneg_safe_int(state.get("f")) or
                       state["n"] <= 0 or (3 * c_eff + 2 * state["f"] >= state["n"]) or gw_comp or b_comp >= 2)
        rec_broken = ("RECOVERY_OPS" in eff) or (not claw_safe)
        if mode == "normal": return norm_broken
        if mode == "recovery": return rec_broken
        return norm_broken and rec_broken

    for k in range(0, len(ROOT_INFRA) + 1):
        for comb in combinations(ROOT_INFRA, k):
            if is_broken(comb):
                return k
    return len(ROOT_INFRA) + 1

def py_evaluate(state, tx, mutations=None):
    mutations = mutations or {}
    domains_valid, domain_errors = validate_inputs(state, tx)
    edges = state["edges"]
    direct = state.get("directCompromised", [])
    eff = sorted(set(direct)) if mutations.get("M2_DROP_DEPENDENCY_CLOSURE") else bfs_closure(edges, direct)
    eff_set = set(eff)
    direct_set = set(direct)
    c_direct_a = sum(1 for i in range(1, state["n"] + 1) if f"A{i}" in direct_set) if is_nonneg_safe_int(state.get("n")) else 0
    c_eff_a = sum(1 for i in range(1, state["n"] + 1) if f"A{i}" in eff_set) if is_nonneg_safe_int(state.get("n")) else 0
    gw_comp = "SIGNING_GATEWAY" in eff_set
    q_star = max(1, state["n"] - c_eff_a - state["f"]) if (is_nonneg_safe_int(state.get("n")) and is_nonneg_safe_int(state.get("f"))) else 1

    quorum_feasible = (is_nonneg_safe_int(state.get("n")) and state["n"] > 0) if mutations.get("M1_DROP_QUORUM_BOUND") else (
        is_nonneg_safe_int(state.get("n")) and is_nonneg_safe_int(state.get("f")) and state["n"] > 0 and (3 * c_eff_a + 2 * state["f"] < state["n"])
    )
    pq_valid = tx.get("strandAPqAttestationValid") is True
    approvals_ok = is_nonneg_safe_int(tx.get("strandAApprovals")) and is_nonneg_safe_int(state.get("n")) and q_star <= tx["strandAApprovals"] <= state["n"]
    ctx_bound = tx.get("contextBound") is True
    ep_match = True if mutations.get("M3_DROP_EPOCH_WATERMARK_GUARD") else (is_nonneg_safe_int(tx.get("txEpoch")) and is_nonneg_safe_int(state.get("ledgerEpoch")) and tx["txEpoch"] == state["ledgerEpoch"])
    wm_adv = True if mutations.get("M3_DROP_EPOCH_WATERMARK_GUARD") else (domains_valid and (tx["txEpoch"] > state["lastAcceptedEpoch"] or (tx["txEpoch"] == state["lastAcceptedEpoch"] and tx["txWatermark"] > state["lastAcceptedWatermark"])))
    cred_active = True if mutations.get("M4_DROP_REVOCATION_GUARD") else (tx.get("credentialId") not in state.get("revocations", {}))
    strand_a_auth = quorum_feasible and pq_valid and approvals_ok and ctx_bound and ep_match and wm_adv and cred_active

    sb_sig = True if mutations.get("M5_DROP_GATEWAY_AND_STRAND_B") else (tx.get("strandBSigValid") is True)
    sb_pol = tx.get("strandBPolicyPreserved") is True
    amt_ok = "INVALID_AMOUNT_SATS" not in domain_errors
    gw_ok = True if mutations.get("M5_DROP_GATEWAY_AND_STRAND_B") else (not gw_comp)
    claw_ok = True if mutations.get("M6_DROP_CLAWBACK_TIMING_BOUND") else ("INVALID_TIMING_DOMAIN" not in domain_errors and (state["tauDetect"] + state["tauSign"] + state["tauMempool"] < state["deltaCsv"]))
    strand_b_auth = sb_sig and sb_pol and amt_ok and gw_ok
    tx_accepted = domains_valid and strand_a_auth and strand_b_auth

    custody = "CONTAINED"
    if not gw_ok: custody = "CUSTODY_ENFORCEMENT_FAILURE"
    elif not quorum_feasible and c_eff_a > c_direct_a: custody = "DEPENDENCY_COLLAPSE"
    elif not quorum_feasible: custody = "QUORUM_BROKEN"
    elif not claw_ok: custody = "RECOVERY_TIMING_UNSAFE"

    return {
        "custody": custody, "txAccepted": tx_accepted, "clawbackTimingSafe": claw_ok,
        "layer1Code": classify_l1(bool(state.get("keyExposed")), bool(state.get("crqcActive"))),
        "cEffA": c_eff_a, "gatewayCompromised": gw_comp,
        "minCutNormal": compute_min_cut(state, "normal"),
        "minCutRecovery": compute_min_cut(state, "recovery"),
        "minCutCombined": compute_min_cut(state, "combined")
    }

def mulberry32_next(a):
    a = (a + 0x6D2B79F5) & 0xFFFFFFFF
    t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
    t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) ^ t
    t &= 0xFFFFFFFF
    return a, ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

def verify_monte_carlo(mc):
    cfg = mc["config"]
    assert is_nonneg_safe_int(cfg["seed"]) and cfg["seed"] <= 4294967295
    assert is_nonneg_safe_int(cfg["trials"]) and 10 <= cfg["trials"] <= 50000
    assert is_nonneg_safe_int(cfg["deltaCsv"])
    a = cfg["seed"] & 0xFFFFFFFF
    failures = 0
    for _ in range(cfg["trials"]):
        a, u1 = mulberry32_next(a); a, u2 = mulberry32_next(a)
        a, u3 = mulberry32_next(a); a, u4 = mulberry32_next(a)
        tot = cfg["detectBase"] + cfg["signBase"] + cfg["mempoolBase"] + u1 * 10.0
        if u2 < cfg["pCongestion"]: tot += cfg["congestionSpike"]
        if u3 < cfg["pPinning"]: tot += cfg["pinningDelay"]
        if u4 < cfg["pGatewayDegraded"]: tot += cfg["gatewayDelay"]
        if tot >= cfg["deltaCsv"]: failures += 1
    assert failures == mc["failures"], f"MC failures mismatch: py={failures} js={mc['failures']}"

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 crv_diff_verify.py crv_phase17c_evidence.json")
        sys.exit(2)
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        bundle = json.load(fh)

    assert sha256_hex("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    exp_sha = bundle["receipt"]["canonicalExportSha256"]
    actual_sha = sha256_hex(canonical_json(bundle["record"]))
    assert actual_sha == exp_sha, f"Receipt SHA-256 mismatch: {actual_sha} != {exp_sha}"
    print(f"[OK] Canonical SHA-256 receipt verified: {actual_sha}")

    rec = bundle["record"]
    # 1. Independently verify all 6 mutation witnesses (NEVER trust killed flags)
    for m in rec["mutationAudit"]:
        mid = m["mutationId"]
        base_py = py_evaluate(m["witnessState"], m["witnessTx"], {})
        mut_py = py_evaluate(m["witnessState"], m["witnessTx"], {mid: True})
        if mid == "M6_DROP_CLAWBACK_TIMING_BOUND":
            assert not base_py["clawbackTimingSafe"] and mut_py["clawbackTimingSafe"], f"{mid} witness invalid!"
        else:
            assert not base_py["txAccepted"] and mut_py["txAccepted"], f"{mid} witness invalid!"
        print(f"[OK] Independently verified counterexample witness for {mid}")

    # 2. Independently verify all 14 differential vectors
    for v in rec["differentialVectors"]:
        py_res = py_evaluate(v["state"], v["tx"], {})
        exp = v["expected"]
        for k in ("custody", "txAccepted", "layer1Code", "cEffA", "gatewayCompromised", "minCutNormal", "minCutRecovery", "minCutCombined"):
            assert py_res[k] == exp[k], f"{v['id']} mismatch on {k}: py={py_res[k]} js={exp[k]}"
        print(f"[OK] {v['id']}: parity exact ({py_res['custody']} / tx={py_res['txAccepted']} / {py_res['layer1Code']})")

    # 3. Independently verify Monte Carlo config + mulberry32
    verify_monte_carlo(rec["monteCarlo"])
    print(f"[OK] Monte Carlo mulberry32 exact parity verified (failures={rec['monteCarlo']['failures']}/{rec['monteCarlo']['trials']})")
    print("ALL INDEPENDENT PYTHON VERIFICATION CHECKS PASSED (EXIT 0).")

if __name__ == "__main__":
    main()
