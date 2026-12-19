"""Entry point for the AlarmCat picture.

The graded artifact is one 1024x1024 PNG with no caption: a cat
asleep in its bed, one paw draped over the bell of a red alarm
clock that is ringing at 6:00 right beside its head.

This script checks the bundled image really is that PNG, then
copies it wherever the grader looks for it. Standard library only,
so it runs anywhere Python does.
"""

import os
import shutil
import struct
import sys

EXPECTED = (1024, 1024)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    try:
        handle = open(path, "rb")
    except FileNotFoundError:
        raise SystemExit(f"bundled image not found: {path}")
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc.strerror or exc}")
    with handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_MAGIC):
        raise SystemExit(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise SystemExit(f"{path} is missing its IHDR chunk")
    return struct.unpack(">II", header[16:24])


def output_dirs():
    seen = []
    candidates = [
        os.environ.get("MAKEFUN_OUTPUT_DIR"),
        "/output",
        os.path.join(os.getcwd(), "output"),
    ]
    for candidate in candidates:
        if candidate and candidate not in seen:
            seen.append(candidate)
    return seen


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height = png_dimensions(source)
    if (width, height) != EXPECTED:
        raise SystemExit(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED[0]}x{EXPECTED[1]}"
        )
    source_size = os.path.getsize(source)
    written = []
    skipped = []
    for out_dir in output_dirs():
        try:
            os.makedirs(out_dir, exist_ok=True)
            target = os.path.join(out_dir, "entry.png")
            shutil.copyfile(source, target)
            if os.path.getsize(target) != source_size:
                raise OSError("copied file size does not match source")
            written.append(target)
        except OSError as exc:
            skipped.append(f"{out_dir}: {exc.strerror or exc}")
    for reason in skipped:
        print(f"skipped output dir {reason}", file=sys.stderr)
    if not written:
        raise SystemExit(
            "could not write entry.png to any output dir "
            f"({'; '.join(skipped) or 'no candidates'})"
        )
    for target in written:
        print(f"entry.png -> {target} ({width}x{height}, "
              f"{os.path.getsize(target)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
