#!/usr/bin/env python3
"""Build a portable, self-contained Engineer Hunter ZIP for offline handoff.

Uses only the Python standard library. It copies the human/agent instructions
and the complete skills/engineer-hunter tree, writes a SHA-256 manifest, then
checks the resulting ZIP without executing any Skill code.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "engineer-hunter"
INCLUDE_FILES = (
    "README.md",
    "INSTALL.md",
    "docs/INSTALLATION.md",
)
REQUIRED_SKILL_FILES = (
    "SKILL.md",
    "references/validation-protocol.md",
    "references/tool-requirements.md",
    "references/p2-first-slice.md",
    "references/archive-schema-v2.md",
    "scripts/validate_research.py",
    "scripts/protocol_v2.py",
    "scripts/owner_input.py",
    "tests/test_validate_research.py",
    "tests/test_v2_contract.py",
    "evals/quality-cases.json",
)
REQUIRED_DIRS = ("references", "templates", "scripts", "tests", "evals")
BUNDLE_ROOT = "engineer-hunter-offline"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def skill_version() -> str:
    text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r'^[ \t]*version:\s*["\']?([^"\'\s]+)', text, re.MULTILINE)
    if not match:
        raise ValueError("Skill version is missing from SKILL.md front matter")
    return match.group(1)


def collect_files() -> list[tuple[Path, str]]:
    for relative in INCLUDE_FILES:
        if not (ROOT / relative).is_file():
            raise FileNotFoundError(f"Required bundle file is missing: {relative}")
    for relative in REQUIRED_SKILL_FILES:
        if not (SKILL_ROOT / relative).is_file():
            raise FileNotFoundError(f"Required Skill file is missing: skills/engineer-hunter/{relative}")
    for relative in REQUIRED_DIRS:
        directory = SKILL_ROOT / relative
        if not directory.is_dir() or not any(p.is_file() for p in directory.rglob("*")):
            raise FileNotFoundError(f"Required Skill directory is empty or missing: {directory}")

    selected: dict[str, Path] = {}
    for relative in INCLUDE_FILES:
        path = ROOT / relative
        selected[relative] = path
    for path in SKILL_ROOT.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Symlinks are not allowed in the bundle: {path}")
        if any(part in {".work", ".pytest_cache"} for part in path.parts):
            continue
        if path.is_file() and path.suffix not in {".pyc"} and "__pycache__" not in path.parts:
            relative = path.relative_to(ROOT).as_posix()
            selected[relative] = path

    return [(path, relative) for relative, path in sorted(selected.items())]


def default_output(version: str) -> Path:
    return ROOT / "dist" / f"engineer-hunter-offline-v{version}.zip"


def build(output: Path) -> tuple[str, int]:
    version = skill_version()
    files = collect_files()
    output = output.expanduser().resolve()
    if output.suffix.lower() != ".zip":
        raise ValueError("Output file must have a .zip extension")
    dist_dir = (ROOT / "dist").resolve()
    if ROOT in output.parents and dist_dir not in output.parents:
        raise ValueError("When output is inside the repository, it must be placed in dist/")

    entries: list[tuple[str, bytes]] = []
    manifest_files = []
    for source, relative in files:
        data = source.read_bytes()
        entries.append((f"{BUNDLE_ROOT}/{relative}", data))
        manifest_files.append({
            "path": relative,
            "size_bytes": len(data),
            "sha256": sha256(data),
        })

    manifest = {
        "package": "engineer-hunter",
        "skill_version": version,
        "entrypoint": "skills/engineer-hunter/SKILL.md",
        "bootstrap": "INSTALL.md",
        "files": manifest_files,
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    entries.append((f"{BUNDLE_ROOT}/BUNDLE-MANIFEST.json", manifest_bytes))

    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for archive_name, data in entries:
                archive.writestr(archive_name, data)

        with zipfile.ZipFile(output, "r") as archive:
            bad_entry = archive.testzip()
            if bad_entry is not None:
                raise zipfile.BadZipFile(f"CRC check failed for {bad_entry}")
            actual_names = set(archive.namelist())
            expected_names = {name for name, _ in entries}
            if actual_names != expected_names:
                raise zipfile.BadZipFile("ZIP contents do not match the generated file manifest")
            for archive_name, data in entries:
                if archive.read(archive_name) != data:
                    raise zipfile.BadZipFile(f"Content verification failed for {archive_name}")
    except Exception:
        output.unlink(missing_ok=True)
        raise

    return str(output), len(files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Output ZIP path (default: dist/engineer-hunter-offline-vVERSION.zip)")
    args = parser.parse_args()

    try:
        version = skill_version()
        output, count = build(args.output or default_output(version))
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Created and verified: {output}")
    print(f"Skill version: {version}")
    print(f"Payload files: {count}")
    print("Included: README.md, INSTALL.md, docs/INSTALLATION.md, full skills/engineer-hunter/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
