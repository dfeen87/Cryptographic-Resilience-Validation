"""Compile fresh Phase 17 Lean source with a pinned kernel and audit all theorems."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

VERSION = "version 4.19.0"
RELEASE = "6caaee842e94"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
DECL = re.compile(r"^theorem ([A-Za-z_][A-Za-z0-9_]*)\b", re.MULTILINE)
FORBIDDEN = re.compile(r"\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide|implemented_by|opaque)\b")
MARKER = "@@phase17_"


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def write_json(path: Path, value: object) -> None:
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(payload, encoding="utf-8")
    temp.replace(path)


def source_register(source: str) -> list[str]:
    if [line.strip() for line in source.splitlines() if line.lstrip().startswith("import ")] != ["import Std"]:
        raise ValueError("unapproved Lean import")
    if FORBIDDEN.search(source) or any(line.lstrip().startswith("#") for line in source.splitlines()):
        raise ValueError("unapproved Lean command or proof escape")
    declarations = DECL.findall(source)
    if not declarations or len(set(declarations)) != len(declarations):
        raise ValueError("empty or duplicate theorem register")
    if len(re.findall(r"\btheorem\s+[A-Za-z_]", source)) != len(declarations):
        raise ValueError("unexpected theorem layout")
    return ["Phase17." + name for name in declarations]


def parse(output: str, expected: list[str], compiler_exit: int, diagnostics: str = "") -> dict[str, dict[str, object]]:
    if compiler_exit != 0 or diagnostics.strip():
        raise ValueError(f"compiler failed or emitted diagnostics (exit={compiler_exit}): {diagnostics}")
    rows: dict[str, dict[str, object]] = {}
    rest = output.splitlines()
    for name in expected:
        if not rest or rest.pop(0) != MARKER + "begin " + name:
            raise ValueError(f"missing or misordered theorem {name}")
        proof_lines = []
        while rest and rest[0] != MARKER + "type " + name:
            proof_lines.append(rest.pop(0))
        if not rest or len(proof_lines) != 1:
            raise ValueError(f"missing or duplicate axiom report for {name}")
        rest.pop(0)
        report = proof_lines[0]
        no_axioms = f"'{name}' does not depend on any axioms"
        axiom_match = re.fullmatch(rf"'{re.escape(name)}' depends on axioms: \[(.*)\]", report)
        if report != no_axioms and not axiom_match:
            raise ValueError(f"unexpected dependency report for {name}: {report}")
        axioms = axiom_match[1].split(", ") if axiom_match else []
        if len(axioms) != len(set(axioms)) or not set(axioms) <= ALLOWED:
            raise ValueError(f"unapproved transitive axioms for {name}: {axioms}")
        type_lines = []
        while rest and not rest[0].startswith(MARKER):
            type_lines.append(rest.pop(0))
        if not type_lines or not type_lines[0].startswith(name + " "):
            raise ValueError(f"missing theorem type for {name}")
        rows[name] = {"axioms": axioms, "type": "\n".join(type_lines)}
    if rest != [MARKER + "end"] or len(rows) != len(expected) or not rows:
        raise ValueError("incomplete or unexpected compiler transcript")
    return rows


def audit(lean: str, source_path: Path, out: Path) -> dict[str, dict[str, object]]:
    out.mkdir(parents=True, exist_ok=True)
    manifest = out / "lean_declarations.json"
    for filename in ("lean_declarations.json", "lean_receipt.json", "lean_version.txt",
                     "lean.stdout.log", "lean.stderr.log"):
        (out / filename).unlink(missing_ok=True)
    source = source_path.read_bytes()
    names = source_register(source.decode("utf-8"))
    version = subprocess.run([lean, "--version"], capture_output=True, text=True, check=True)
    (out / "lean_version.txt").write_text(version.stdout + version.stderr, encoding="utf-8")
    if VERSION not in version.stdout or RELEASE not in version.stdout or version.stderr:
        raise ValueError(f"unexpected Lean version or release: {version.stdout!r}")
    commands = []
    for name in names:
        commands.extend((
            f'#eval IO.println "{MARKER}begin {name}"',
            f"#print axioms {name}",
            f'#eval IO.println "{MARKER}type {name}"',
            f"#check {name}",
        ))
    commands.append(f'#eval IO.println "{MARKER}end"')
    suffix = "\n".join(commands)
    with TemporaryDirectory(prefix="phase17-lean-") as work:
        path = Path(work) / "Qualified.lean"
        generated = source + b"\n" + suffix.encode("utf-8") + b"\n"
        path.write_bytes(generated)
        command = [lean, "-DwarningAsError=true", "-o", "Qualified.olean", "Qualified.lean"]
        result = subprocess.run(command, cwd=work, capture_output=True)
        olean = Path(work) / "Qualified.olean"
        (out / "lean.stdout.log").write_bytes(result.stdout)
        (out / "lean.stderr.log").write_bytes(result.stderr)
        rows = parse(
            result.stdout.decode("utf-8", errors="replace"),
            names,
            result.returncode,
            result.stderr.decode("utf-8", errors="replace"),
        )
        if not olean.exists():
            raise ValueError("Lean compiler produced no olean artifact")
        olean_sha = digest(olean.read_bytes())
    write_json(manifest, rows)
    receipt = {
        "allowed_axioms": sorted(ALLOWED),
        "command": ["lean", "-DwarningAsError=true", "-o", "Qualified.olean", "Qualified.lean"],
        "declaration_count": len(rows),
        "declarations_sha256": digest(manifest.read_bytes()),
        "olean_sha256": olean_sha,
        "source_sha256": digest(source),
        "stderr_sha256": digest((out / "lean.stderr.log").read_bytes()),
        "stdout_sha256": digest((out / "lean.stdout.log").read_bytes()),
        "version": version.stdout.strip(),
    }
    write_json(out / "lean_receipt.json", receipt)
    print(f"Audited {len(rows)} Phase 17 Lean declarations cleanly")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    audit(args.lean, Path(__file__).with_name("Phase17Proofs.lean"), args.out)
