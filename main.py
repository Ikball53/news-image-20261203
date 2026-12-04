"""Deliver the bundled front-page image to the output folder.

The artwork ships beside this script as entry.png. At run time we
place a byte-for-byte copy into the directory named by OUTPUT_DIR,
falling back to /output when that variable is unset or blank.
Only the standard library is used, so the script runs anywhere.
"""

import os
import shutil
import sys
from pathlib import Path


def destination_folder():
    """Return the folder that should receive the image copy."""
    chosen = os.environ.get("OUTPUT_DIR", "").strip()
    return Path(chosen) if chosen else Path("/output")


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing bundled image: {source}", file=sys.stderr)
        return 1
    folder = destination_folder()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.png"
    # copyfile keeps the bytes identical; metadata is not needed.
    shutil.copyfile(source, target)
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
