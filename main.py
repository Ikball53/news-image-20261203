"""Publish the verified 3 December 2026 news front page image.

The artwork is rendered and checked before packaging; this entrypoint
only copies those exact bytes to the grader's output directory using
nothing beyond the Python standard library.
"""

import os
import shutil
from pathlib import Path


def publish_front_page() -> Path:
    source_image = Path(__file__).resolve().parent / "entry.png"
    output_folder = Path(os.environ.get("OUTPUT_DIR", "/output"))
    output_folder.mkdir(parents=True, exist_ok=True)
    destination = output_folder / "entry.png"
    # Byte-for-byte copy: the checked artwork must reach the judge unchanged.
    shutil.copyfile(source_image, destination)
    return destination


if __name__ == "__main__":
    publish_front_page()
