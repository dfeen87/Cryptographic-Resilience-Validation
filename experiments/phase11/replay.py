"""Project the pinned Regtest observations into the Phase 10K branch ledger."""
import json
from pathlib import Path
import sys

from containment import Probe, System, Token, costs, exposure

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase10k"))
from ledger import Ledger, Lot, Transfer, Observations


def replay(result):
    # This is a reconstruction of a fixed experiment, never a chain parser.
    if (result["chain"] != "regtest" or result["version"] != 300200 or result["peers"] != 0
            or result["quantum_operation"] is not False
            or result["ordinary_wallet_witness"] is not True
            or result["same_signed_bytes_at_heights"] != [101, 103]
            or result["restored_at_height"] != 102
            or result["off_chain_decisions"] != [True, False, False]
            or result["core_mempool_before_after_epoch"] != [True, True]):
        raise ValueError("unrecognized observation")
    original = Lot(5000000000, 5000000000)
    out = result["active_successor_sats"]
    fee = result["fee_per_active_path_sats"]
    payment = Transfer(("old",), (("new", Lot(out, out)),), fee=Lot(fee, fee))
    ledger = Ledger()
    ledger.add("100", None, Transfer((), (("old", original),), inflow=original))
    ledger.add("101a", "100", payment)
    ledger.add("101b", "100", Transfer((), ()))
    ledger.add("102b", "101b", Transfer((), ()))
    ledger.add("103b", "102b", payment)
    record = Observations(ledger)
    rows, probes = [], []
    # Start just after off-chain expiry. Equal synthetic dwell per sampled view.
    for t, tip in enumerate(("100", "101a", "102b", "103b")):
        state = record.active(record.observe(tip, 1))
        if ledger.replay(tip) != state:
            raise AssertionError("snapshot mismatch")
        key, lot = state.live[0]
        rows.append([tip, key, lot.tag, state.fees.tag])
        # Narrow endpoint: can these already signed bytes consume the original?
        paths = ((("signed", t),),) if key == "old" else ()
        probes.append(Probe(t, lot.tag, paths))
    model = System((0,)*4, frozenset(), (Token("signed", frozenset(), frozenset()),),
                   frozenset(["signed"]), (), tuple(probes))
    return {"views": rows, "original_satoshi_views": exposure(model, costs(model), 0)}


if __name__ == "__main__":
    print(json.dumps(replay(json.loads((HERE / "REGTEST.json").read_text())["aggregate"])))
