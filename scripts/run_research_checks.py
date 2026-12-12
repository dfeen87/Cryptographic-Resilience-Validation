"""Run preserved research checks in a temporary historical-layout workspace.

Only tracked working-tree files are copied. The seven relocated test sources
retain their exact bytes; no frozen manifest or checked-out source is rewritten.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "tests/layout.json"
EXPECTED = ['test_appendix_bcd_validation.py','test_formal_verification.py','test_phase7a_audit.py','test_phase7b.py','test_phase7c.py','test_phase7d.py','test_phase7e.py']


def relocation_map():
    entries = json.loads(RECEIPT.read_text(encoding="utf-8"))["relocations"]
    mapping = {row["historical_path"]: row for row in entries}
    if len(entries) != len(EXPECTED) or sorted(mapping) != sorted(EXPECTED):
        raise ValueError("Unexpected regression relocation inventory")
    for name, row in mapping.items():
        if row["current_path"] != f"tests/{name}":
            raise ValueError("Unexpected regression relocation path")
        data = (ROOT / row["current_path"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError(f"Relocated test bytes differ: {name}")
        git_blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if git_blob != row["git_blob"]:
            raise ValueError(f"Relocated Git blob differs: {name}")
    return mapping


def historical_path(name):
    """Resolve only explicitly relocated historical evidence references."""
    path = Path(name)
    if str(path) in EXPECTED and not path.exists():
        return Path("tests") / path
    return path


def prepare(destination):
    mapping = relocation_map()
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=ROOT
    ).decode("utf-8").split("\0")
    relocated = {row["current_path"]: name for name, row in mapping.items()}
    if not set(relocated).issubset(tracked) or set(EXPECTED).intersection(tracked):
        raise ValueError("Tracked regression layout differs from receipt")
    for name in filter(None, tracked):
        source = ROOT / name
        target = destination / relocated.get(name, name)
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"Unexpected tracked file type: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for name, row in mapping.items():
        if hashlib.sha256((destination / name).read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Workspace test bytes differ: {name}")
    if any((destination / row["current_path"]).exists() for row in mapping.values()):
        raise ValueError("Duplicate test paths in compatibility workspace")


def run(mode, output=None, archive=None):
    with tempfile.TemporaryDirectory(prefix="crv-checks-") as tmp:
        cwd = Path(tmp)
        prepare(cwd)
        py = sys.executable
        if mode == "regression":
            command = [py, "-m", "unittest", "-v",
                       "test_appendix_bcd_validation", "test_phase7a_audit"]
        elif mode == "formal":
            command = [py, "-m", "unittest", "-v", "test_formal_verification",
                       "test_phase7b", "test_phase7c", "test_phase7d", "test_phase7e"]
        elif mode == "quick":
            command = [py, "-m", "experiments.phase7e_replay", "quick"]
        elif mode == "integrity":
            command = [py, "-m", "experiments.phase7e_replay", "integrity"]
            if archive is not None:
                source = Path(archive).resolve()
                try:
                    source = cwd / source.relative_to(ROOT)
                except ValueError:
                    pass
                command.extend(["--output-dir", str(source)])
        elif mode == "phase7a":
            if output is None:
                raise ValueError("Phase 7A report requires --output")
            command = [py, "scripts/phase7a_report.py", "--output", str(cwd / "phase7a_report.json")]
        else:
            raise ValueError(mode)
        subprocess.run(command, cwd=cwd, check=True)
        if mode == "phase7a":
            shutil.copyfile(cwd / "phase7a_report.json", Path(output).resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("regression", "formal", "quick", "integrity", "phase7a"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--output-dir", type=Path, help="Optional Phase 7E archive for integrity checks")
    args = parser.parse_args()
    run(args.mode, output=args.output, archive=args.output_dir)


if __name__ == "__main__":
    main()
