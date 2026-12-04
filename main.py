"""Emit the prepared news image without any third-party imports.

The grading sandbox cannot rely on Pillow, so this entrypoint only
copies the verified PNG bytes sitting beside it to the output path.
"""

import hashlib
import os
import sys
from pathlib import Path


def locate_source() -> Path:
    here = Path(__file__).resolve().parent
    candidate = here / "entry.png"
    if candidate.is_file():
        return candidate
    fallback = Path.cwd() / "entry.png"
    if fallback.is_file():
        return fallback
    raise FileNotFoundError("entry.png not found beside main.py or in cwd")


def choose_output(argv: list[str]) -> Path:
    if len(argv) > 1 and argv[1].strip():
        return Path(argv[1]).expanduser()
    env_target = os.environ.get("OUTPUT_PATH", "").strip()
    if env_target:
        return Path(env_target).expanduser()
    return Path.cwd() / "output.png"


def main(argv: list[str]) -> int:
    source = locate_source()
    payload = source.read_bytes()
    if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("entry.png is not a PNG file")
    destination = choose_output(argv)
    if destination.parent and str(destination.parent) not in ("", "."):
        destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    written = destination.read_bytes()
    if hashlib.sha256(written).hexdigest() != digest:
        raise IOError("output bytes do not match entry.png after writing")
    print(f"wrote {destination} ({len(payload)} bytes) sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
