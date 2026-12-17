#!/usr/bin/env python3
"""Check the sealed test set and the frozen configuration against their recorded SHA-256."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEAL = ROOT / "data/adversarial/release_test4/seal.json"
FROZEN = ROOT / "configs/final/final_config_v5.json"
# Local connection settings with account details. Pinned by the manifest, never published.
WITHHELD = {"configs/models/gemini_omniroute.yaml"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    expected = {
        str((SEAL.parent / name).relative_to(ROOT)): digest
        for name, digest in json.loads(SEAL.read_text())["files_sha256"].items()
    }
    expected |= json.loads(FROZEN.read_text())["files"]
    failed = []
    for name, digest in sorted(expected.items()):
        path = ROOT / name
        if name in WITHHELD and not path.exists():
            print(f"withheld: {name}")
        elif not path.exists() or sha256(path) != digest:
            failed.append(name)
    for name in failed:
        print(f"MISMATCH: {name}")
    print(f"{len(expected) - len(failed)}/{len(expected)} entries accepted")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
