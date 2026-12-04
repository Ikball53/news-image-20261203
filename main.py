#!/usr/bin/env python3
"""Deliver the finished Global Briefing poster to the grading harness.

The artwork ships pre-rendered as entry.png next to this script.
All this entrypoint does is place a byte-identical copy where the
harness expects it, using only the standard library.
"""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def poster_source() -> Path:
    """Return the entry.png that lives beside this file."""
    here = Path(__file__).resolve().parent
    return here / "entry.png"


def destination_folder() -> Path:
    """Resolve the output directory from the environment."""
    configured = os.environ.get("OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def deliver() -> int:
    source = poster_source()
    if not source.is_file():
        print(f"missing poster file: {source}", file=sys.stderr)
        return 1

    payload = source.read_bytes()
    if not payload.startswith(PNG_MAGIC):
        print("poster payload is not a valid PNG", file=sys.stderr)
        return 1

    target_dir = destination_folder()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    target.write_bytes(payload)

    # Confirm what landed on disk matches the shipped poster size.
    written = target.stat().st_size
    if written != len(payload):
        print(f"size mismatch after write: {written} != {len(payload)}", file=sys.stderr)
        return 1

    print(f"poster delivered: {target} ({written} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(deliver())
