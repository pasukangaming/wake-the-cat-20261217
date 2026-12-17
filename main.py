#!/usr/bin/env python3
"""Entrypoint for 'World's Worst Alarm Clock: Wake the Cat'.

The picture was drawn locally by draw_wake_cat.py and ships as
entry.png. This program only validates that file and copies it to the
grader's output directory, using nothing but the standard library, so
the run cannot fail on a missing font or imaging library.
"""

import os
import shutil
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PICTURE = ROOT / "entry.png"
DEST_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def inspect_png(path):
    blob = path.read_bytes()
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"{path.name}: not a PNG")
    if len(blob) > MAX_BYTES:
        raise SystemExit(f"{path.name}: {len(blob)} bytes, over the 1 MiB cap")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != EXPECTED:
        raise SystemExit(f"{path.name}: {width}x{height}, want 1024x1024")
    return len(blob)


def main():
    size = inspect_png(PICTURE)
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    target = DEST_DIR / "entry.png"
    shutil.copyfile(PICTURE, target)
    print(f"wrote {target} (1024x1024, {size} bytes)")


if __name__ == "__main__":
    main()
