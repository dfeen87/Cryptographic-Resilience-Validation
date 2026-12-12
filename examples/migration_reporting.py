"""Compare a completed and a delayed declared migration without touching a wallet."""
from copy import deepcopy
from pathlib import Path
from runpy import run_path

from crv.migration import MigrationReportingEngine

FIXTURE = run_path(str(Path(__file__).with_name("value_time.py")))
BASE = FIXTURE["MODEL"]
TRAJECTORY = FIXTURE["TRAJECTORY"]

def run():
    completed = deepcopy(BASE)
    delayed = deepcopy(BASE)
    del delayed["assets"][1]["confirmed_stage"]
    result = MigrationReportingEngine().compare(delayed, completed, TRAJECTORY)
    data = result.to_dict()
    assert data["baseline_report"]["assessment"]["migration"]["J3"]["value"] == 400
    assert data["candidate_report"]["assessment"]["migration"]["J3"]["value"] == 300
    assert data["baseline_report"]["timeline"][-1]["pending_sats"] == 100
    assert data["candidate_report"]["timeline"][-1]["pending_sats"] == 0
    assert data["objective_relation"] == "candidate_dominates"
    return result

if __name__ == "__main__":
    print(run().to_json())
