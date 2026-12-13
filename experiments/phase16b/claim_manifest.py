"""Link qualified claims to passing dependency-audit records and exact Lean types."""
import argparse
import json
from pathlib import Path

NAME = "Phase16B."
SOURCE = "verification/phase16b/Phase16BProofs.lean"
CLAIMS = {
    "T13g": ("complete_within_the_stated_binary_game",
             ("theorem13g", "simRounds_spec", "idle_extension", "silent_attains"),
             "N ≥ 1, k ≥ 2, deterministic policies, global Nat budgets, reverse signal histories"),
    "M1_age_tail": ("auxiliary", ("strict_tail_index", "capS_matchLe_iff", "clip_advance"),
                    "Hall deficiency and Python state correspondence are deductive"),
    "M2_selection": ("auxiliary", ("sufCount_drop_eq","modulo_no_wrap_collision"),
                     "Requires a descending input. Circular placement and warm exchange remain deductive"),
    "M3_induction": ("auxiliary", ("same_width_tail_simulation","finite_word_simulation",
                                            "repeated_word_survival","one_layer_coverage"),
                     "Abstract action-wise simulation hypothesis. Slot correspondence remains deductive"),
    "M4_unit": ("auxiliary", ("sufCount_stepAges_succ","greedy_dominates_horizon_tv"),
                "The horizon lemma assumes legal maximal sequences. The sharp product condition is deductive"),
    "M7_R3": ("auxiliary", ("multistep_r3_revoc_family_valid","multistep_r3_overlap_family_valid"),
              "Given stage matching bounds, verifies family arithmetic. Schedule realization and minimality are deductive"),
    "A1_supplied_schedule": ("auxiliary", ("zero_cutoff_final","indep_set_reduction_exact",
                                          "indep_set_realizable_step_refresh"),
                             "Arithmetic only. Graph realization and complexity reduction are deductive"),
    "A2_compact": ("auxiliary", ("partition_n2_gadget_exact",),
                   "Final-cutoff arithmetic. Encoding and complexity are deductive"),
    "A4_price": ("auxiliary", ("gap_async_lower","gap_common_lower","gap_attaining_counts"),
                 "Domain-count abstraction. Lane-action and cutoff correspondence are deductive and finite SMT checked"),
    "T13e": ("canonical_set_equivalences", ("canonical_safety_iff","canonical_intersection_iff"),
             "Canonical upward closure for a fixed compromise. Lane fixture and deployment scope are separate"),
}
FORBIDDEN = (
    "phase 15b was machine-checked", "phase 15b lean passed",
    "199,659 independent trials", "unconditional n=2 hardness",
    "q=4 positive fixture", "proves production security",
)


def checked_manifest(audit):
    declarations = audit["declarations"]
    if not declarations or audit["count"] != len(declarations):
        raise ValueError("invalid audited theorem register")
    claims = {}
    for key,(status,names,scope) in CLAIMS.items():
        entries = {}
        for name in names:
            full = NAME+name
            if full not in declarations:
                raise ValueError(f"claim {key} references unaudited declaration {full}")
            entries[full]=declarations[full]
        claims[key]={"scope":scope,"status":status,"declarations":entries}
    return {"source":SOURCE,"source_sha256":audit["source_sha256"],
            "kernel":"Lean 4.19.0 / 6caaee842e94","audited_count":audit["count"],
            "claims":claims,"all_audited_declarations":declarations}


def validate_prose(text):
    lowered=text.casefold()
    if any(phrase in lowered for phrase in FORBIDDEN):
        raise ValueError("unsupported claim in manuscript corrections")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--audit",type=Path,required=True)
    outputs=ap.add_mutually_exclusive_group(required=True)
    outputs.add_argument("--check",type=Path)
    outputs.add_argument("--out",type=Path)
    args=ap.parse_args()
    result=checked_manifest(json.loads(args.audit.read_text()))
    if args.check:
        if result!=json.loads(args.check.read_text()):
            raise ValueError("fresh checked declarations do not match tracked claims")
    else:
        args.out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(f"Linked {len(result['claims'])} claims to {result['audited_count']} audited declarations")
