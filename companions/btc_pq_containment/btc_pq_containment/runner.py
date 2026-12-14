"""Deterministic verification runner, Unicode note renderer, and HTML/SVG figure generator.

Executes all modules under PYTHONHASHSEED=1 and PYTHONHASHSEED=2 in isolated
subprocesses, asserts byte-identical results.json, writes outputs/results.json,
outputs/summary_unicode.txt, outputs/figure.html, and generates checksums.sha256.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any

from .core import CONDITIONAL_DISCLAIMER, CONDITIONAL_WITNESS_TAGS, canonical_json_dumps
from .rollback import evaluate_shrincs_rollback_vs_stateless
from .routes import run_routes_analysis
from .sunset import run_sunset_analysis

MAX_SUMMARY_CHARS = 3000


def build_full_results() -> dict[str, Any]:
    """Assemble deterministic full calculation payload across all three modules."""
    routes_res = run_routes_analysis(budget=0)
    rollback_res = evaluate_shrincs_rollback_vs_stateless()
    sunset_res = run_sunset_analysis()
    return {
        "package": "btc_pq_containment",
        "version": "0.1.0",
        "python_target": "3.12",
        "preprint": {
            "title": (
                "Containment After Classical Signature Failure: "
                "Exact Boundaries for Placement, Renewal, Maintenance and Reactive Defense"
            ),
            "author": "Don Michael Feeney Jr.",
            "date": "2026-12-14",
            "theorems_applied": ["Theorem 1", "Theorem 2", "Theorem 4", "Theorem 8", "Proposition M7"],
        },
        "witness_scope": CONDITIONAL_WITNESS_TAGS,
        "modules": {
            "routes": routes_res,
            "rollback": rollback_res,
            "sunset": sunset_res,
        },
    }


def render_summary_unicode(results: dict[str, Any]) -> str:
    """Render compact <= 3,000-char Unicode-math technical summary from exact results."""
    mods = results["modules"]
    scenarios = {s["scenario_id"]: s for s in mods["routes"]["scenarios"]}
    t12 = mods["routes"]["type1_vs_type2_counterexample"]
    cons = mods["routes"]["conservation_checks"]

    rb = mods["rollback"]
    diag = rb["preprint_section5_diagnostic"]
    sf = rb["shrincs_stateful_rollback"]
    sl = rb["shrincs_stateless_fallback"]

    ss = mods["sunset"]
    t8 = ss["theorem8"]
    n100 = {row["mu"]: row for row in t8["horizon_N100_k4_A6_phi0"]}
    n16 = {row["mu"]: row for row in t8["horizon_N16_k4_A6_phi0"]}
    n100_p1 = {row["mu"]: row for row in t8["horizon_N100_k4_A6_phi1"]}
    m7_rows = {row["d"]: row for row in ss["proposition_m7"]["sizing_by_duration"]}

    def _sc_line(sid: str, short_name: str) -> str:
        s = scenarios[sid]
        rho_s = s["rho_target_display"]
        exp_pct = s["exposure"]["max_exposure"]["percent"]
        status = s["exposure"]["status"]
        return f"• {short_name}: ρ={rho_s}, E(0;w)={exp_pct} [{status}]"

    lines = [
        "BTC POST-QUANTUM CONTAINMENT — CONDITIONAL FINITE-WORLD WITNESSES (Q: broken secp256k1)",
        "Scope: Conditional finite-world witnesses under granted failure Q; NOT probability, quantum resistance, or deployment assurance.",
        "",
        "1) §4 Route Containment & Max Exposure at b=0 (Thm 1–2; Y_t+Z_t+e_t=Y_0+G_t):",
        _sc_line("legacy_exposed_key", "Legacy exposed-key (34%)"),
        _sc_line("hash_hidden_at_rest", "Hash-hidden (66%, at rest)"),
        _sc_line("hash_hidden_mempool", "Hash-hidden (66%, mempool)"),
        _sc_line("p2mr_alone_at_rest", "BIP-360 P2MR alone (at rest)"),
        _sc_line("p2mr_alone_mempool", "BIP-360 P2MR alone (mempool)"),
        _sc_line("disjunctive_secp256k1_or_shrincs", "Disjunctive secp256k1 ∨ SHRINCS"),
        _sc_line("conjunctive_secp256k1_and_shrincs", "Conjunctive secp256k1 ∧ SHRINCS"),
        _sc_line("bip361_phase_a", "BIP-361 Phase A (~3y deposit halt)"),
        _sc_line("bip361_phase_b", "BIP-361 Phase B (~5y sunset)"),
        (
            f"• Type 1 3-of-5 overlay vs Type 2: ρ_Type1={t12['rho_type1_overlay_only']} "
            f"(safe b≤2) → ρ_Type1+Type2={t12['rho_type1_plus_type2_settlement']}, "
            f"E(0)={t12['combined_exposure_at_b0']['percent']} [Cor. 1 counterexample]"
        ),
        (
            f"• Cohort conservation: baseline={cons['baseline_at_rest']['conserved']}, "
            f"Phase-A={cons['phase_a_migration']['conserved']} "
            f"({cons['phase_a_migration']['lhs_Y_plus_Z_plus_e']['decimal']}="
            f"{cons['phase_a_migration']['rhs_Y0_plus_G']['decimal']})"
        ),
        "",
        "2) §5 Thm 4 Version Reuse & SHRINCS Rollback (r=max(0,q−g(b)−1), h=(N−dr)⁺):",
        (
            f"• Preprint check (q=3,g(1)=1,d=2,w=(1,4,1,9)): r={diag['r']}, h={diag['h']}, "
            f"OPT={diag['optimal_exposure']['decimal']} (vs naive {diag['naive_all_positions_sum']['decimal']}), "
            f"sched={tuple(diag['attaining_schedule'])}"
        ),
        (
            f"• SHRINCS stateful rollback (N={sf['N']}, d={sf['d']}, r={sf['r']}): "
            f"h={sf['h']} exposed, min E_w={sf['optimal_exposure']['decimal']} BTC "
            f"(naive {sf['naive_all_positions_sum']['decimal']}), {sf['stateful_total_witness_bytes']} B (8×548 B)"
        ),
        (
            f"• SHRINCS stateless fallback (d_eff={sl['d']}): h={sl['h']}, E_w={sl['optimal_exposure']['decimal']} BTC, "
            f"{sl['stateless_total_witness_bytes']} B (8×5777 B, {sl['byte_overhead_ratio']['decimal']}×; no state counter)"
        ),
        "",
        "3) §8 Thm 8 Sunset Minimax (OPT=min(C_static,J), C_static=⌊(N−1)/(k−1)⌋, J=1+⌊(A+φ−k)/(k−1−μ)⌋):",
        (
            f"• k=4, A=6, φ=0, N=100 (C_static={n100[0]['c_static']}): "
            f"OPT(μ=0,1,2)={n100[0]['opt']},{n100[1]['opt']},{n100[2]['opt']} → "
            f"μ=3=k−1 cliff: OPT={n100[3]['opt']} [silent-threat collapse]"
        ),
        (
            f"• N=16 (C_static={n16[0]['c_static']}): OPT(μ=0..3)={','.join(str(n16[i]['opt']) for i in range(4))}; "
            f"N=100, φ=1: OPT(μ=0..3)={','.join(str(n100_p1[i]['opt']) for i in range(4))}"
        ),
        "",
        "4) §7.2 Prop. M7 Custodian Sizing (b=a=1, exclusion: n_rev=4d+8 @ q=d+2 vs n_ov=6d+8 @ q=2d+2):",
        "• "
        + " | ".join(
            f"d={d}: {m7_rows[d]['immediate_revocation']['n']}(q={m7_rows[d]['immediate_revocation']['q']}) vs "
            f"{m7_rows[d]['overlap']['n']}(q={m7_rows[d]['overlap']['q']}) [+{m7_rows[d]['overlap_premium_lanes']}]"
            for d in (1, 2, 3, 4)
        ),
    ]
    text = "\n".join(lines) + "\n"
    if len(text) > MAX_SUMMARY_CHARS:
        raise AssertionError(
            f"summary_unicode.txt exceeded {MAX_SUMMARY_CHARS} chars (got {len(text)})"
        )
    return text


def render_figure_html(results: dict[str, Any]) -> str:
    """Render static standalone HTML + inline SVG visualizing routes and Theorem 8 cliff."""
    mods = results["modules"]
    scenarios = mods["routes"]["scenarios"]
    t8 = mods["sunset"]["theorem8"]
    n100_p0 = t8["horizon_N100_k4_A6_phi0"]
    n100_p1 = t8["horizon_N100_k4_A6_phi1"]
    m7_rows = mods["sunset"]["proposition_m7"]["sizing_by_duration"]
    rb = mods["rollback"]
    sf = rb["shrincs_stateful_rollback"]
    sl = rb["shrincs_stateless_fallback"]

    # Build Panel A SVG rows (Route Containment Matrix).
    row_h = 34
    left_margin = 370
    bar_max_w = 192
    panel_a_svg_rows: list[str] = []
    for idx, sc in enumerate(scenarios):
        y = 54 + idx * row_h
        exp_dec = float(sc["exposure"]["max_exposure"]["decimal"])
        # Normalize bar width against cohort/route max weight (1.0 = 100%).
        bar_w = max(0.0, min(1.0, exp_dec)) * bar_max_w
        is_contained = sc["exposure"]["contained"]
        fill_color = "#0f766e" if is_contained else "#dc2626"
        badge_bg = "#ccfbf1" if is_contained else "#fee2e2"
        badge_fg = "#115e59" if is_contained else "#991b1b"
        status_txt = "CONTAINED" if is_contained else "EXPOSED"
        label = html.escape(sc["label"])
        rho_txt = html.escape(sc["rho_target_display"])
        exp_pct = html.escape(sc["exposure"]["max_exposure"]["percent"])
        row_bg = "#f8fafc" if idx % 2 == 0 else "#ffffff"
        panel_a_svg_rows.append(
            f'<rect x="6" y="{y - 21}" width="748" height="{row_h - 4}" rx="4" fill="{row_bg}"/>'
            f'<text x="14" y="{y}" font-size="11" font-weight="500" fill="#0f172a">{label}</text>'
            f'<rect x="320" y="{y - 14}" width="34" height="19" rx="4" fill="#e2e8f0"/>'
            f'<text x="337" y="{y}" font-size="11" font-weight="700" text-anchor="middle" fill="#1e293b">{rho_txt}</text>'
            f'<rect x="{left_margin}" y="{y - 13}" width="{bar_max_w}" height="16" rx="3" fill="#e2e8f0"/>'
            f'<rect x="{left_margin}" y="{y - 13}" width="{bar_w:.1f}" height="16" rx="3" fill="{fill_color}"/>'
            f'<text x="{left_margin + bar_max_w + 10}" y="{y}" font-size="11" font-weight="700" fill="#0f172a">{exp_pct}</text>'
            f'<rect x="648" y="{y - 14}" width="88" height="19" rx="9" fill="{badge_bg}"/>'
            f'<text x="692" y="{y - 1}" font-size="9.5" font-weight="700" text-anchor="middle" fill="{badge_fg}">{status_txt}</text>'
        )

    panel_a_height = 54 + len(scenarios) * row_h + 18

    # Build Panel B SVG (Theorem 8 Cliff at N=100, k=4, A=6).
    # X: mu in [0, 4], Y: OPT in [0, 36]
    px0, py0, pw, ph = 58, 40, 460, 214

    def tx(mu_val: int) -> float:
        return px0 + (mu_val / 4.0) * pw

    def ty(opt_val: int) -> float:
        return py0 + ph - (opt_val / 36.0) * ph

    # Y gridlines
    y_ticks = [0, 5, 10, 20, 30, 33]
    grid_svg: list[str] = []
    for yt in y_ticks:
        yy = ty(yt)
        stroke = "#cbd5e1" if yt != 33 else "#f59e0b"
        dash = ' stroke-dasharray="4 3"' if yt == 33 else ""
        grid_svg.append(
            f'<line x1="{px0}" y1="{yy:.1f}" x2="{px0 + pw}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>'
            f'<text x="{px0 - 8}" y="{yy + 4:.1f}" font-size="10.5" text-anchor="end" fill="#475569">{yt}</text>'
        )
    for mu_val in range(5):
        xx = tx(mu_val)
        grid_svg.append(
            f'<line x1="{xx:.1f}" y1="{py0}" x2="{xx:.1f}" y2="{py0 + ph}" stroke="#e2e8f0" stroke-width="1"/>'
            f'<text x="{xx:.1f}" y="{py0 + ph + 26}" font-size="11" font-weight="600" text-anchor="middle" fill="#1e293b">μ={mu_val}</text>'
        )

    # Shaded silent-threat zone mu >= k - 1 = 3
    cliff_x = tx(3)
    grid_svg.append(
        f'<rect x="{cliff_x:.1f}" y="{py0}" width="{px0 + pw - cliff_x:.1f}" height="{ph}" fill="#fef2f2" opacity="0.85"/>'
        f'<line x1="{cliff_x:.1f}" y1="{py0}" x2="{cliff_x:.1f}" y2="{py0 + ph}" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5 3"/>'
        f'<text x="{cliff_x + 8:.1f}" y="{py0 + 102}" font-size="10.5" font-weight="700" fill="#991b1b">Silent-threat</text>'
        f'<text x="{cliff_x + 8:.1f}" y="{py0 + 116}" font-size="10.5" font-weight="700" fill="#991b1b">boundary: μ ≥ k−1</text>'
        f'<text x="{cliff_x + 8:.1f}" y="{py0 + 131}" font-size="10" fill="#991b1b">Static C_static = 33</text>'
    )

    pts_p0 = " ".join(f"{tx(r['mu']):.1f},{ty(r['opt']):.1f}" for r in n100_p0)
    pts_p1 = " ".join(f"{tx(r['mu']):.1f},{ty(r['opt']):.1f}" for r in n100_p1)

    dot_labels_p0: list[str] = []
    for r in n100_p0:
        cx = tx(r["mu"])
        cy = ty(r["opt"])
        if r["mu"] in (0, 2):
            lbl_x, lbl_y, anchor = cx, cy + 16.0, "middle"
        elif r["mu"] == 3:
            lbl_x, lbl_y, anchor = cx - 9.0, cy - 8.0, "end"
        else:
            lbl_x, lbl_y, anchor = cx, cy - 10.0, "middle"
        dot_labels_p0.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#1d4ed8" stroke="#ffffff" stroke-width="1.5"/>'
            f'<text x="{lbl_x:.1f}" y="{lbl_y:.1f}" font-size="10.5" font-weight="700" text-anchor="{anchor}" fill="#1e3a8a">{r["opt"]}</text>'
        )
    dots_p0 = "".join(dot_labels_p0)
    dots_p1 = "".join(
        f'<circle cx="{tx(r["mu"]):.1f}" cy="{ty(r["opt"]):.1f}" r="4" fill="#0f766e" stroke="#ffffff" stroke-width="1.2"/>'
        for r in n100_p1
    )

    legend_p0 = " → ".join(str(r["opt"]) for r in n100_p0[:4])
    legend_p1 = " → ".join(str(r["opt"]) for r in n100_p1[:4])
    sf_n = len(sf["weights"])
    sf_mean_b = round(sf["stateful_mean_sig_bytes"])
    sl_n = len(sl["weights"])
    sl_sig_b = sl["stateless_sig_bytes_per_tx"]

    # Panel C inset: Proposition M7 4d+8 vs 6d+8 bar comparison
    m7_bars: list[str] = []
    for i, row in enumerate(m7_rows):
        bx = 44 + i * 124
        n_rev = row["immediate_revocation"]["n"]
        n_ov = row["overlap"]["n"]
        h_rev = (n_rev / 34.0) * 90.0
        h_ov = (n_ov / 34.0) * 90.0
        base_y = 140
        m7_bars.append(
            f'<rect x="{bx}" y="{base_y - h_rev:.1f}" width="32" height="{h_rev:.1f}" rx="3" fill="#0f766e"/>'
            f'<text x="{bx + 16}" y="{base_y - h_rev - 5:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="#0f766e">{n_rev}</text>'
            f'<rect x="{bx + 36}" y="{base_y - h_ov:.1f}" width="32" height="{h_ov:.1f}" rx="3" fill="#b45309"/>'
            f'<text x="{bx + 52}" y="{base_y - h_ov - 5:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="#b45309">{n_ov}</text>'
            f'<text x="{bx + 34}" y="{base_y + 16}" font-size="10.5" font-weight="600" text-anchor="middle" fill="#1e293b">d={row["d"]} (+{row["overlap_premium_lanes"]})</text>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BTC Post-Quantum Containment Witnesses (Theorems 1, 2, 4, 8 &amp; Prop. M7)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 24px;
    background: #f1f5f9;
    color: #0f172a;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    line-height: 1.45;
  }}
  .container {{
    max-width: 1280px;
    margin: 0 auto;
  }}
  .header {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 16px;
  }}
  .header h1 {{
    margin: 0 0 6px 0;
    font-size: 20px;
    font-weight: 700;
    color: #0f172a;
  }}
  .subtitle {{
    font-size: 13px;
    color: #475569;
    margin: 0 0 10px 0;
  }}
  .banner {{
    background: #fffbeb;
    border: 1px solid #f59e0b;
    border-left: 5px solid #d97706;
    border-radius: 6px;
    padding: 9px 12px;
    font-size: 12.5px;
    font-weight: 600;
    color: #78350f;
  }}
  .grid {{
    display: grid;
    grid-template-columns: 1.18fr 1fr;
    gap: 16px;
    align-items: start;
  }}
  .card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 16px 18px;
  }}
  .card h2 {{
    margin: 0 0 4px 0;
    font-size: 15.5px;
    font-weight: 700;
    color: #0f172a;
  }}
  .card p.caption {{
    margin: 0 0 10px 0;
    font-size: 12px;
    color: #475569;
  }}
  .right-col {{
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .metric-strip {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-top: 8px;
  }}
  .metric-box {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 10px 12px;
    font-size: 12px;
  }}
  .metric-box .k {{
    font-size: 11px;
    font-weight: 600;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }}
  .metric-box .v {{
    font-size: 16px;
    font-weight: 700;
    color: #0f172a;
    margin-top: 2px;
  }}
  svg {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .footer {{
    margin-top: 14px;
    font-size: 11.5px;
    color: #475569;
    text-align: center;
  }}
  @media (max-width: 1080px) {{
    .grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Containment After Classical Signature Failure: Bitcoin Late-2026 PQ Proposals</h1>
    <p class="subtitle">
      Exact finite-world verification of Theorems 1, 2, 4, 8 and Proposition M7 across BIP-360 (P2MR), SHRINCS (stateful/stateless), and BIP-361 (Phase A/B sunset).
    </p>
    <div class="banner">
      {html.escape(CONDITIONAL_DISCLAIMER)}
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <h2>A. Route Containment Matrix at b = 0 (Theorems 1 &amp; 2)</h2>
      <p class="caption">
        Joint persistent cut ρ(S) and max weighted exposure E(0; w) under granted secp256k1 failure Q and c_s = 0.
      </p>
      <svg viewBox="0 0 760 {panel_a_height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Route Containment Matrix">
        <text x="14" y="24" font-size="11" font-weight="700" fill="#475569">SCENARIO / PROPOSAL</text>
        <text x="337" y="24" font-size="11" font-weight="700" text-anchor="middle" fill="#475569">ρ(S)</text>
        <text x="{left_margin}" y="24" font-size="11" font-weight="700" fill="#475569">MAX EXPOSURE E(0; w)</text>
        <text x="692" y="24" font-size="11" font-weight="700" text-anchor="middle" fill="#475569">VERDICT</text>
        <line x1="6" y1="31" x2="754" y2="31" stroke="#cbd5e1" stroke-width="1"/>
        {"".join(panel_a_svg_rows)}
      </svg>
    </div>

    <div class="right-col">
      <div class="card">
        <h2>B. Theorem 8 Silent-Threat Minimax Cliff (N = 100, k = 4, A = 6)</h2>
        <p class="caption">
          Worst-case reset count OPT(μ) across false-negative budget μ; collapse to static renewal C_static = 33 at μ ≥ k − 1 = 3.
        </p>
        <svg viewBox="0 0 560 306" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Theorem 8 Silent-Threat Cliff">
          {"".join(grid_svg)}
          <polyline fill="none" stroke="#0f766e" stroke-width="2" stroke-dasharray="5 3" points="{pts_p1}"/>
          <polyline fill="none" stroke="#1d4ed8" stroke-width="2.8" points="{pts_p0}"/>
          {dots_p1}
          {dots_p0}
          <text x="288" y="298" font-size="11" font-weight="600" text-anchor="middle" fill="#475569">Global false-negative budget μ (k − 1 = 3 boundary)</text>
          <text x="16" y="150" font-size="11" font-weight="600" text-anchor="middle" transform="rotate(-90 16 150)" fill="#475569">OPT Resets</text>
          <rect x="70" y="48" width="184" height="44" rx="5" fill="#ffffff" stroke="#cbd5e1"/>
          <line x1="80" y1="63" x2="102" y2="63" stroke="#1d4ed8" stroke-width="2.8"/>
          <text x="108" y="67" font-size="10.5" fill="#0f172a">φ = 0 ({legend_p0})</text>
          <line x1="80" y1="80" x2="102" y2="80" stroke="#0f766e" stroke-width="2" stroke-dasharray="5 3"/>
          <text x="108" y="84" font-size="10.5" fill="#0f172a">φ = 1 ({legend_p1})</text>
        </svg>
      </div>

      <div class="card">
        <h2>C. Theorem 4 Rollback &amp; Prop. M7 Custodian Sizing</h2>
        <p class="caption">
          SHRINCS stateful counter rollback (d = 4, N = 8) vs stateless fallback, and M7 clean-start lane minima (4d+8 vs 6d+8).
        </p>
        <div class="metric-strip">
          <div class="metric-box">
            <div class="k">SHRINCS Stateful Rollback</div>
            <div class="v">{sf['optimal_exposure']['decimal']} BTC exposed (h={sf['h']})</div>
            <div>{sf['stateful_total_witness_bytes']} B ({sf_n} × {sf_mean_b} B) · r={sf['r']}</div>
          </div>
          <div class="metric-box">
            <div class="k">SHRINCS Stateless Fallback</div>
            <div class="v">{sl['optimal_exposure']['decimal']} BTC reuse (h={sl['h']})</div>
            <div>{sl['stateless_total_witness_bytes']} B ({sl_n} × {sl_sig_b} B, {sl['byte_overhead_ratio']['decimal']}×) · no state counter</div>
          </div>
        </div>
        <svg viewBox="0 0 560 168" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Proposition M7 Custodian Lane Sizing" style="margin-top:8px;">
          <line x1="30" y1="140" x2="532" y2="140" stroke="#cbd5e1" stroke-width="1"/>
          {"".join(m7_bars)}
          <rect x="34" y="6" width="194" height="40" rx="5" fill="#f8fafc" stroke="#cbd5e1"/>
          <rect x="44" y="14" width="10" height="10" rx="2" fill="#0f766e"/>
          <text x="60" y="23" font-size="10" fill="#0f172a">Immediate rev: 4d+8</text>
          <rect x="44" y="30" width="10" height="10" rx="2" fill="#b45309"/>
          <text x="60" y="39" font-size="10" fill="#0f172a">Overlap (+2d): 6d+8</text>
        </svg>
      </div>
    </div>
  </div>

  <div class="footer">
    Conditional finite-world witnesses under granted failure Q (broken classical secp256k1). All counts and exposures are deterministic model deductions, not empirical probabilities or operational assurances.
  </div>
</div>
</body>
</html>
"""


def _write_single_run(output_dir: Path) -> tuple[Path, Path, Path]:
    """Run all computations once in the current process and write artifacts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    results = build_full_results()
    results_path = output_dir / "results.json"
    summary_path = output_dir / "summary_unicode.txt"
    figure_path = output_dir / "figure.html"

    results_path.write_text(canonical_json_dumps(results), encoding="utf-8")
    summary_path.write_text(render_summary_unicode(results), encoding="utf-8")
    figure_path.write_text(render_figure_html(results), encoding="utf-8")
    return results_path, summary_path, figure_path


def write_checksums(package_root: Path) -> Path:
    """Write SHA-256 checksums for source, tests, and output files."""
    targets: list[Path] = []
    for folder in ("btc_pq_containment", "tests", "outputs"):
        base = package_root / folder
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith(".pyc"):
                targets.append(p)
    for top_name in ("pyproject.toml", "README.md"):
        top_path = package_root / top_name
        if top_path.exists():
            targets.append(top_path)

    lines: list[str] = []
    for path in sorted(targets, key=lambda item: item.relative_to(package_root).as_posix()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rel = path.relative_to(package_root).as_posix()
        lines.append(f"{digest}  {rel}")

    checksum_path = package_root / "checksums.sha256"
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return checksum_path


def run_with_dual_seed_verification(package_root: Path, output_dir: Path) -> dict[str, Any]:
    """Execute full suite twice under PYTHONHASHSEED=1 and 2 and assert byte identity."""
    with tempfile.TemporaryDirectory() as tmpdir:
        dir1 = Path(tmpdir) / "seed1"
        dir2 = Path(tmpdir) / "seed2"

        for seed, target_dir in (("1", dir1), ("2", dir2)):
            env = os.environ.copy()
            env["PYTHONHASHSEED"] = seed
            proc = subprocess.run(
                [sys.executable, "-m", "btc_pq_containment.runner", "--single-run", "--out-dir", str(target_dir)],
                cwd=str(package_root),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(
                    f"Replay with PYTHONHASHSEED={seed} failed ({proc.returncode}):\n{proc.stderr}"
                )

        for fname in ("results.json", "summary_unicode.txt", "figure.html"):
            b1 = (dir1 / fname).read_bytes()
            b2 = (dir2 / fname).read_bytes()
            if b1 != b2:
                raise AssertionError(
                    f"Non-deterministic output detected for {fname} between PYTHONHASHSEED=1 and 2"
                )

        output_dir.mkdir(parents=True, exist_ok=True)
        for fname in ("results.json", "summary_unicode.txt", "figure.html"):
            (output_dir / fname).write_bytes((dir1 / fname).read_bytes())

    checksum_path = write_checksums(package_root)
    return {
        "dual_seed_replay_verified": True,
        "hash_seeds": [1, 2],
        "byte_identical_files": ["results.json", "summary_unicode.txt", "figure.html"],
        "output_dir": str(output_dir),
        "checksums_file": str(checksum_path),
        "disclaimer": CONDITIONAL_DISCLAIMER,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="btc_pq_containment deterministic verification runner")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (defaults to <package_root>/outputs)",
    )
    parser.add_argument(
        "--single-run",
        action="store_true",
        help="Run once in the current process without dual-seed subprocess replay",
    )
    args = parser.parse_args(argv)

    package_root = Path(__file__).resolve().parent.parent
    output_dir = args.out_dir or (package_root / "outputs")

    if args.single_run:
        _write_single_run(output_dir)
        return 0

    report = run_with_dual_seed_verification(package_root, output_dir)
    print(canonical_json_dumps(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
