"""Entry point for the AlarmCat picture.

The graded artifact is a single 1024x1024 PNG with no caption.
This script checks the bundled image really is that PNG, then
copies it into the output directory the grader provides through
MAKEFUN_OUTPUT_DIR (falling back to /output).
"""

import os
import shutil
import struct
import sys

EXPECTED = (1024, 1024)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_MAGIC):
        raise SystemExit(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise SystemExit(f"{path} is missing its IHDR chunk")
    return struct.unpack(">II", header[16:24])


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height = png_dimensions(source)
    if (width, height) != EXPECTED:
        raise SystemExit(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED[0]}x{EXPECTED[1]}"
        )
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    print(f"entry.png -> {target} ({width}x{height}, "
          f"{os.path.getsize(target)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
