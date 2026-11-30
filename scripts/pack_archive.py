#!/usr/bin/env python3
"""Pack one pilot archive deterministically and print its SHA-256."""
from __future__ import annotations

import argparse
import hashlib
import zipfile
from pathlib import Path

FIXED_TIME = (2026, 11, 30, 0, 0, 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = args.archive.resolve()
    output = args.output.resolve()
    if not root.is_dir():
        raise SystemExit(f"archive directory not found: {root}")
    if not output.parent.is_dir():
        raise SystemExit(f"output directory not found: {output.parent}")
    files = sorted(
        path for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    )
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(root).as_posix(), date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    print(f"{output.name}\t{len(files)}\t{output.stat().st_size}\t{digest}")


if __name__ == "__main__":
    main()
