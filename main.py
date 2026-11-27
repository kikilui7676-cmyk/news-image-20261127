#!/usr/bin/env python3
"""news-image-20261127 v4 entrypoint.

Copies the pre-rendered front page (entry.png, built in this session) to
$MAKEFUN_OUTPUT_DIR/entry.png after checking the gate: PNG signature,
at most 1024x1024 pixels, at most 1 MiB, and the expected sha256.
Standard library only; no network, no rendering, fully deterministic.
"""

import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "6fb7c8914dd78b3c8a26b9f98ff4637a7682eb216b1d1fe10634f847bca0546d"
EXPECTED_BYTES = 225204
MAX_BYTES = 1048576
MAX_PIXELS = 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_png_dimensions(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except FileNotFoundError:
        fail("entry.png not found next to main.py")

    if len(data) != EXPECTED_BYTES:
        fail("entry.png size %d != expected %d" % (len(data), EXPECTED_BYTES))
    if len(data) > MAX_BYTES:
        fail("entry.png exceeds 1 MiB")
    width, height = read_png_dimensions(data)
    if width > MAX_PIXELS or height > MAX_PIXELS:
        fail("entry.png is %dx%d, over the 1024x1024 limit" % (width, height))
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("entry.png sha256 mismatch: got " + digest)

    os.makedirs(out_dir, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(data)
    with open(target, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).hexdigest() != digest:
        fail("written output failed re-verification")
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (target, len(data), width, height, digest))


if __name__ == "__main__":
    main()
