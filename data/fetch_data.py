#!/usr/bin/env python3
"""Download and verify the release data files for ferheng-scrape.

Large artifacts live as GitHub Release assets (see data/artifacts.json) instead
of multi-hundred-megabyte chunks committed to Git.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = Path(__file__).resolve().parent / "artifacts.json"


def load_spec() -> dict:
    return json.loads(SPEC_PATH.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(path: Path, artifact: dict) -> bool:
    if not path.is_file():
        print(f"MISSING {path}")
        return False
    size = path.stat().st_size
    if size != artifact["size"]:
        print(f"FAIL    {path}: size {size} != {artifact['size']}")
        return False
    digest = sha256_file(path)
    if digest != artifact["sha256"]:
        print(f"FAIL    {path}: sha256 {digest}")
        return False
    print(f"OK      {path}")
    return True


def asset_url(spec: dict, artifact: dict) -> str:
    return (
        f"https://github.com/{spec['repository']}/releases/download/"
        f"{spec['release_tag']}/{artifact['asset']}"
    )


def download(url: str, destination: Path) -> None:
    print(f"GET     {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "ferheng-data-fetcher/1.0"})
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as out:
        total = int(response.headers.get("Content-Length") or 0)
        done = 0
        next_report = 32 * 1024 * 1024
        while True:
            block = response.read(1 << 20)
            if not block:
                break
            out.write(block)
            done += len(block)
            if done >= next_report:
                suffix = f" / {total / 1048576:.0f} MiB" if total else ""
                print(f"        {done / 1048576:.0f} MiB{suffix}")
                next_report += 32 * 1024 * 1024


def fetch(name: str, spec: dict, dest_root: Path) -> None:
    artifact = spec["artifacts"][name]
    destinations = [dest_root / item for item in artifact["destinations"]]
    present = [path for path in destinations if path.is_file()]
    if len(present) == len(destinations) and all(verify(path, artifact) for path in present):
        return

    temp_dir = Path(tempfile.mkdtemp(prefix="ferheng-"))
    try:
        temp_file = temp_dir / artifact["asset"]
        download(asset_url(spec, artifact), temp_file)
        if not verify(temp_file, artifact):
            raise SystemExit(f"{name}: downloaded file failed verification")
        first = destinations[0]
        first.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(temp_file, first)
        for extra in destinations[1:]:
            extra.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(first, extra)
            verify(extra, artifact)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "names",
        nargs="*",
        help="artifacts to fetch: ferheng, dictionary, or all (default: all)",
    )
    parser.add_argument("--dest-root", type=Path, default=ROOT)
    parser.add_argument("--verify", action="store_true", help="verify existing files only")
    args = parser.parse_args(argv)

    spec = load_spec()
    names = args.names or ["all"]
    if names == ["all"]:
        names = list(spec["artifacts"])
    dest_root = args.dest_root.resolve()

    for name in names:
        if name not in spec["artifacts"]:
            parser.error(f"unknown artifact: {name}")
        artifact = spec["artifacts"][name]
        destinations = [dest_root / item for item in artifact["destinations"]]
        if args.verify:
            present = [path for path in destinations if path.is_file()]
            if not present:
                print(f"MISSING {name}")
                return 1
            if not all(verify(path, artifact) for path in present):
                return 1
        else:
            fetch(name, spec, dest_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
