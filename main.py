#!/usr/bin/env python3
"""Deliver the illustrated front page for Thursday 3 December 2026.

The artwork ships beside this script as entry.png. Running the script
copies those exact bytes into the output folder the grader provides
(OUTPUT_DIR, falling back to /output), creating the folder first when
it does not exist yet. Standard library only, by design.
"""

import hashlib
import os
import pathlib
import sys


def locate_artwork() -> pathlib.Path:
    """Return the path of the PNG bundled next to this file."""
    here = pathlib.Path(__file__).resolve().parent
    candidate = here / "entry.png"
    if not candidate.is_file():
        raise FileNotFoundError(f"bundled artwork missing: {candidate}")
    return candidate


def deliver() -> pathlib.Path:
    """Copy the bundled PNG into OUTPUT_DIR and return its new path."""
    source = locate_artwork()
    destination_dir = pathlib.Path(os.environ.get("OUTPUT_DIR", "/output"))
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / "entry.png"
    payload = source.read_bytes()
    if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise OSError(f"bundled artwork is not a PNG: {source}")
    destination.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    print(f"wrote {destination} ({len(payload)} bytes, sha256 {digest[:16]}...)")
    return destination


def main() -> int:
    try:
        deliver()
    except (FileNotFoundError, OSError) as problem:
        print(f"delivery failed: {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
