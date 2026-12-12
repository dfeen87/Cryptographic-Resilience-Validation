"""Campaign III synthetic comparisons and scoped review judgments."""
from dataclasses import asdict, replace
import json

from model import Appraisal, Claim, Status, qualify


def controls():
    claim = Claim("architecture-a", "policy-a", "build-a", "threat-a", "control-loss",
                  (0, 20), "synthetic-cohort", "registered-domain")
    scoped = tuple(Appraisal(k, claim, Status.YES, "synthetic fixture",
                             "declared positive control", (0, 30)) for k in "MEPIO")
    results = [("complete_logic_control", scoped, Status.YES)]
    for field, supplied in (
        ("architecture", "architecture-b"),
        ("policy", "policy-b"),
        ("build", "build-b"),
        ("threat", "threat-b"),
        ("event", "unauthorized-settlement"),
        ("interval", (0, 10)),
        ("assets", "smaller-cohort"),
        ("domain", "bounded-subdomain"),
    ):
        results.append((field + "_mismatch", scoped[:1] + (
            replace(scoped[1], claim=replace(claim, **{field: supplied})),) + scoped[2:],
            Status.GAP))
    results += [
        ("stale_evidence", scoped[:1] + (replace(scoped[1], validity=(0, 10)),) + scoped[2:], Status.GAP),
        ("conflicting_evidence", scoped + (replace(scoped[1], status=Status.NO,
            reason="contradictory in-scope fixture assertion"),), Status.NO),
        ("incomplete_computation", scoped[:3] + (replace(scoped[3], status=Status.GAP,
            reason="resource budget exhausted"),) + scoped[4:], Status.GAP),
        ("absent_operational_evidence", scoped[:-1], Status.GAP),
    ]
    output = []
    for name, records, expected in results:
        verdict, conditions, issues = qualify(claim, records, 20)
        if verdict is not expected:
            raise AssertionError(name)
        output.append(dict(case=name, claim=asdict(claim), as_of=20,
                           appraisals=[dict(condition=row.condition, status=row.status.value,
                               source=row.source, reason=row.reason, validity=row.validity,
                               scope_difference={key: value for key, value in asdict(row.claim).items()
                                                 if getattr(claim, key) != value}) for row in records],
                           conditions={k: v.value for k, v in conditions.items()},
                           verdict=verdict.value, issues=issues))
    return output


def scenarios():
    # These are review judgments about explicitly scoped claims. They do not
    # turn a source artifact or a test pass into independently measured truth.
    return (
        ("declared_omission", "Signed inventory establishes actual architecture membership",
         ("Conditional cut model fits the declaration", "Matching observer may share the omission",
          "Actual routes are unverified", "Digest and incidence checks ran",
          "Independent coverage observations absent"), "YUUYU", "test_evidence.py; B1", (1, 1, 0, 0, 0)),
        ("observed_common_dependency", "The same inventory is consistent with supplemental observed incidence",
         ("Conditional cut model fits the declaration", "Supplemental incidence contradicted inventory",
          "Actual routes are unverified", "Incidence discrepancy was detected",
          "Appraisal concerns provided fixture observations"), "YNUYY", "test_evidence.py; B1", (1, 1, 0, 0, 1)),
        ("mempool_as_block_oracle", "Mempool rejection implies invalidity in a valid local Regtest block",
         ("Claim is an operational implication", "Single disposable fixture and pinned context",
          "Zero-fee spend was included after policy rejection", "Tested Core path and readback applied",
          "Local inclusion with one confirmation observed"), "OYNYY", "observations.json; C1", (0, 0, 0, 0, 1)),
        ("control_alarm", "The disjunctive alarm cut carries over to the tested deployment",
         ("Union minimum proved for common initiating universe", "Actual root and route completeness unknown",
          "Native witness and external approval have distinct roles", "End-to-end event refinement open",
          "No observed compromise trial"), "YUOUU", "matrix.psv; Core 30.2 protocol probes", (1, 0, 0, 0, 0)),
        ("separate_process_availability", "One stopped child still leaves two of three valid responses in the fixture",
         ("Model uses a two-of-three threshold", "Process layout known to harness on one host",
          "Bitcoin settlement excluded from this claim", "Empirical fixture path exercised",
          "Two valid responses observed"), "YYOOY", "observations.json; 10E", (0, 0, 0, 0, 1)),
        ("physical_independence", "Three child responders provide three physical trust domains in this fixture",
         ("Separate labels do not establish independent failures", "Both designs have one host and common coordinator",
          "Bitcoin settlement excluded", "Worker count cannot establish physical independence",
          "Common-outage fixture removed all replies"), "UNOUN", "processes.py; observations.json; 10E", (1, 0, 0, 0, 1)),
        ("migration_before_reversal", "The observed transfer supports full deployment assurance for the pre-reversal projection",
         ("Fixed synthetic lineage meets the model assumptions", "Actual authority and root coverage unverified",
          "Mature native witness transfer included and confirmed", "General correspondence unproved",
          "Journal and active-chain values matched isolated fixture"), "YUYUY", "operations.py; observations.json; 10F", (1, 0, 1, 1, 1)),
        ("migration_after_reversal", "The reported confirmed projection remains valid after the active-chain change",
         ("The claim exceeds fixed-lineage scope", "No authenticated branch/time evidence chain",
          "Active-chain successor absent after forced reversal", "The probe withdraws the old projection",
          "Predecessor restoration and successor absence observed"), "OUNYY", "operations.py; observations.json; F1", (1, 0, 0, 1, 1)),
    )


def review():
    from model import criterion

    statuses = dict(Y=Status.YES, N=Status.NO, U=Status.GAP, O=Status.OUT)
    screens = ("structural_cut", "authentication", "protocol", "fixed_state", "operational_pass")
    rows = []
    for name, claim, reasons, vector, source, outcomes in scenarios():
        conditions = {k: statuses[v] for k, v in zip("MEPIO", vector, strict=True)}
        rows.append(dict(case=name, claim=claim, evidence=source,
                         assessment={k: {"status": v.value, "reason": r}
                                     for (k, v), r in zip(conditions.items(), reasons, strict=True)},
                         verdict=criterion(conditions).value,
                         screens={k: "accept" if v else "withhold"
                                  for k, v in zip(screens, outcomes, strict=True)}))
    return rows


if __name__ == "__main__":
    print(json.dumps({"synthetic_controls": controls(), "scenario_review": review()},
                     indent=2, sort_keys=True))
