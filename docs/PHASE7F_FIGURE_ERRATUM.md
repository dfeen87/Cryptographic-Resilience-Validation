# Phase 7F figure erratum — migration comparator

**Proposed / Modeled. Label-only correction following author review of Paper II.**

Panel C of the archived [Phase 7F evidence overview](../reports/phase7f/evidence_overview.svg) incorrectly identifies Make-Before-Break as the migration strategy comparator. The [registered Phase 7C protocol](PHASE7C_CONFIRMATORY_PROTOCOL.md) defines M1 as batch minus largest-first, and the [Phase 7C results](PHASE7C_STATISTICAL_ROBUSTNESS.md) explicitly report policy differences relative to largest-first. The [source summary](../reports/phase7c/summary.json) and [Phase 7F evidence tables](../reports/phase7f/evidence_tables.json) agree, including zero differences for the largest-first reference row in both populations.

- Original label: `C. Migration exposure relative to Make-Before-Break`
- Corrected label: `C. Migration exposure relative to Largest-First`

Make-before-break is a governance ordering, not the policy comparator for this panel.

The [corrected display figure](../reports/phase7f/evidence_overview_corrected.svg) replaces only the title text, with all other SVG bytes unchanged. No numerical values, coordinates, intervals, denominators, model assumptions, experiment records or scientific conclusions were changed. The original SVG, [historical renderer](../experiments/phase7f_figures.py) and [original figure source map](../reports/phase7f/figure_sources.json) are retained for exact historical replay. The historical renderer intentionally reproduces the original label; use the corrected display figure for interpretation.

## Verification and reproduction

From the repository root:

```sh
python scripts/verify_phase7f_figure_correction.py
python scripts/verify_phase7f_figure_correction.py --output /tmp/evidence_overview_corrected.svg
```

The [correction verifier](../scripts/verify_phase7f_figure_correction.py) checks the frozen source and table digests, compares the migration series to the Phase 7C summary, verifies the zero reference row and validates the exact label-only SVG transformation. Output must be a fresh path.

| Artifact | SHA-256 |
| --- | --- |
| Original SVG | `5e5ed75e80a8251d5b496605133236b43b478cfcb5334c0415513742247d22f9` |
| Corrected SVG | `e04b70e1eb2e8f5ac56b2c43ad153035cf1fe099516a1ad51c288c4fb6360c8f` |
| Phase 7C summary | `2b729e0ef8176000150881ef619ce6f252dd905c729f4b6761f22e0265e916b8` |
| Phase 7F tables | `42dd7e9254319827180260b1bcda4175c873ed3980ca684de64ae2658ad34591` |

The original Phase 7F evidence commit remains [fd187b0](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/fd187b04ff119c1e52d661549eaeb105cd4e31b4). This erratum is a presentation correction, not a new experiment or a change to the archived scientific record.
