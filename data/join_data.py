#!/usr/bin/env python3
"""Reassemble the chunked release data in data/parts/ and verify SHA-256."""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS_DIR = Path(__file__).resolve().parent / "parts"

ARTIFACTS = {
    "ferheng": {
        "prefix": "ferheng.db",
        "destinations": ["ferheng.db"],
        "size": 210427904,
        "sha256": "16ef0de3cecaacf253d40b3bcb3cc92014d6766ae316535b32ec0a117eec5443",
    },
    "dictionary": {
        "prefix": "dictionary.db",
        "destinations": [
            "artifacts/dictionary.db",
            "android/app/src/main/assets/database/dictionary.db",
        ],
        "size": 321966080,
        "sha256": "78f5ecf0a249aea7967abe381e6319f8c7c93bdd66ae01d9f4db67c07b3d0868",
    },
    "apk": {
        "prefix": "app-debug.apk",
        "destinations": ["android/app/build/outputs/apk/debug/app-debug.apk"],
        "size": 116996562,
        "sha256": "767f588225a9272c68931a8ad33b4d7513b739256c60e7c856bd072f804a8d29",
    },
    "gradle": {
        "prefix": "gradle-8.11.1.zip",
        "destinations": [".tools/gradle.zip"],
        "size": 136920070,
        "sha256": "f397b287023acdba1e9f6fc5ea72d22dd63669d59ed4a289a29b1a76eee151c6",
    },
}


def chunk_files(prefix: str) -> list[Path]:
    return sorted(PARTS_DIR.glob(prefix + ".[0-9][0-9][0-9]"))


def verify_file(path: Path, spec: dict) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    if path.stat().st_size != spec["size"] or digest.hexdigest() != spec["sha256"]:
        raise SystemExit(f"{path}: checksum/size mismatch")


def join_artifact(name: str, dest_root: Path, verify_only: bool) -> None:
    spec = ARTIFACTS[name]
    destinations = [dest_root / item for item in spec["destinations"]]

    if verify_only:
        existing = [path for path in destinations if path.is_file()]
        if not existing:
            raise SystemExit(f"{name}: no assembled file to verify")
        for path in existing:
            verify_file(path, spec)
            print(f"OK   {path}")
        return

    parts = chunk_files(spec["prefix"])
    if not parts:
        raise SystemExit(f"{name}: no parts found in {PARTS_DIR}")
    expected = [f'{spec["prefix"]}.{index:03d}' for index in range(1, len(parts) + 1)]
    if [part.name for part in parts] != expected:
        raise SystemExit(f"{name}: parts are not contiguous: {[p.name for p in parts]}")

    first = destinations[0]
    first.parent.mkdir(parents=True, exist_ok=True)
    temp = first.with_name(first.name + ".joining")
    digest = hashlib.sha256()
    size = 0
    with temp.open("wb") as out:
        for part in parts:
            with part.open("rb") as source:
                while True:
                    block = source.read(1 << 20)
                    if not block:
                        break
                    out.write(block)
                    digest.update(block)
                    size += len(block)
    if size != spec["size"] or digest.hexdigest() != spec["sha256"]:
        temp.unlink(missing_ok=True)
        raise SystemExit(f"{name}: checksum/size mismatch after join")
    temp.replace(first)
    print(f"OK   {first} ({len(parts)} parts, {size} bytes)")

    for extra in destinations[1:]:
        extra.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(first, extra)
        verify_file(extra, spec)
        print(f"COPY {extra}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "names",
        nargs="*",
        help="artifacts to join: ferheng, dictionary, apk, gradle, or all (default: all)",
    )
    parser.add_argument(
        "--dest-root",
        type=Path,
        default=ROOT,
        help="directory to write reconstructed files into (default: project root)",
    )
    parser.add_argument("--verify", action="store_true", help="only verify assembled files")
    args = parser.parse_args(argv)

    names = args.names or ["all"]
    dest_root = args.dest_root.resolve()
    for name in names:
        if name == "all":
            for artifact in ARTIFACTS:
                join_artifact(artifact, dest_root, args.verify)
        elif name in ARTIFACTS:
            join_artifact(name, dest_root, args.verify)
        else:
            parser.error(f"unknown artifact: {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
