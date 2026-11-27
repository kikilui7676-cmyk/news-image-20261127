#!/usr/bin/env python3
"""news-image-20261127 entrypoint.

Copies the pre-rendered front page (entry.png, 52 stories from Friday
27 November 2026) into $MAKEFUN_OUTPUT_DIR/entry.png, then verifies the
copy against the competition gate: PNG, at most 1 MiB, at most 1024x1024.

Standard library only. No network, no rendering, no fonts: the image is
shipped in the repository, so both grader runs write identical bytes.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
EXPECTED_SHA256 = "5882e0f47cbab94be089a98cf8dfa6c60edeec574351efd4a1683d8a5d42dcc6"
EXPECTED_BYTES = 208468


def fail(message):
    print("main.py: error: " + message, file=sys.stderr)
    sys.exit(1)


def read_png_size(data):
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("entry.png is not a PNG file")
    if data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk")
    ihdr_length = struct.unpack(">I", data[8:12])[0]
    if ihdr_length != 13:
        fail("entry.png IHDR chunk is %d bytes, expected 13" % ihdr_length)
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isfile(source):
        fail("entry.png missing next to main.py")

    with open(source, "rb") as handle:
        data = handle.read()

    if len(data) != EXPECTED_BYTES:
        fail("entry.png is %d bytes, expected %d" % (len(data), EXPECTED_BYTES))
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        fail("entry.png sha256 does not match the pinned value")
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB cap" % len(data))
    width, height = read_png_size(data)
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        fail("entry.png is %dx%d, over the 1024x1024 cap" % (width, height))

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    with open(target, "r+b") as handle:
        handle.flush()
        os.fsync(handle.fileno())

    with open(target, "rb") as handle:
        copied = handle.read()
    if copied != data:
        fail("written entry.png differs from the source")
    print("entry.png: %dx%d, %d bytes, sha256 %s"
          % (width, height, len(copied), hashlib.sha256(copied).hexdigest()))


if __name__ == "__main__":
    main()
