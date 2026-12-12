"""Verify or reproduce the label-only Phase 7F display correction."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "reports/phase7f/evidence_overview.svg"
CORRECTED = ROOT / "reports/phase7f/evidence_overview_corrected.svg"
SUMMARY = ROOT / "reports/phase7c/summary.json"
TABLES = ROOT / "reports/phase7f/evidence_tables.json"
OLD = b"C. Migration exposure relative to Make-Before-Break"
NEW = b"C. Migration exposure relative to Largest-First"
ORIGINAL_SHA256 = "5e5ed75e80a8251d5b496605133236b43b478cfcb5334c0415513742247d22f9"
CORRECTED_SHA256 = "e04b70e1eb2e8f5ac56b2c43ad153035cf1fe099516a1ad51c288c4fb6360c8f"
SUMMARY_SHA256 = "2b729e0ef8176000150881ef619ce6f252dd905c729f4b6761f22e0265e916b8"
TABLES_SHA256 = "42dd7e9254319827180260b1bcda4175c873ed3980ca684de64ae2658ad34591"


def checked_bytes(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected source digest: {path.name}")
    return data


def corrected_bytes():
    original = checked_bytes(ORIGINAL, ORIGINAL_SHA256)
    summary = json.loads(checked_bytes(SUMMARY, SUMMARY_SHA256))["migration"]
    tables = json.loads(checked_bytes(TABLES, TABLES_SHA256))["phase7c_migration"]
    for strategy, populations in tables.items():
        for population, data in populations.items():
            if data != summary[f"{strategy}:{population}"]:
                raise ValueError("Migration plot data differ from Phase 7C")
    for population in ("unconditional", "both_complete"):
        if summary[f"largest:{population}"]["mean"] != [0, 0]:
            raise ValueError("Largest-first reference row is not zero")
    if original.count(OLD) != 1 or NEW in original:
        raise ValueError("Unexpected archived panel title")
    updated = original.replace(OLD, NEW, 1)
    ET.fromstring(updated)
    if hashlib.sha256(updated).hexdigest() != CORRECTED_SHA256:
        raise ValueError("Unexpected corrected figure digest")
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write to a new output path")
    args = parser.parse_args()
    expected = corrected_bytes()
    if args.output is None:
        if CORRECTED.read_bytes() != expected:
            raise ValueError("Corrected figure is not the exact label-only patch")
        print("Phase 7F comparator correction verified; original evidence unchanged.")
    else:
        with args.output.open("xb") as destination:
            destination.write(expected)
        print("Corrected figure written to fresh destination.")


if __name__ == "__main__":
    main()
