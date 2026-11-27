#!/usr/bin/env python3
"""news-image-20261127 v3 entrypoint.

Copies the bundled front page (entry.png, rendered in this session) into
$MAKEFUN_OUTPUT_DIR. Stdlib only: no Pillow, no network, no clock.

Before writing, the PNG is verified against its known sha256, byte size
and dimensions (width/height parsed straight from the IHDR chunk), so a
corrupt or swapped bundle fails loudly instead of shipping a bad image.
The output is byte-identical to the bundled file, so repeated runs agree.
"""

import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "24006eeeeb58cfdcb2f964304af3b3d739eb41d6f906d6fa7dc93e09ef607e5a"
EXPECTED_BYTES = 194936
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"


def png_dimensions(data):
    """Return (width, height) from a PNG byte string, or raise ValueError."""
    if len(data) < 29 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file (bad signature)")
    length, ctype = struct.unpack(">I4s", data[8:16])
    if ctype != b"IHDR" or length != 13:
        raise ValueError("not a PNG file (first chunk is not IHDR)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set (usage: "
              "MAKEFUN_OUTPUT_DIR=out python3 main.py)", file=sys.stderr)
        return 1
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SOURCE_NAME)
    with open(src, "rb") as fh:
        data = fh.read()
    if len(data) != EXPECTED_BYTES:
        print("size mismatch: got %d bytes, expected %d"
              % (len(data), EXPECTED_BYTES), file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print("sha256 mismatch: got %s" % digest, file=sys.stderr)
        return 1
    width, height = png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("dimensions mismatch: got %dx%d, expected %dx%d"
              % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT),
              file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, OUTPUT_NAME)
    with open(dest, "wb") as fh:
        fh.write(data)
    with open(dest, "rb") as fh:
        written = fh.read()
    if len(written) != len(data) or \
            hashlib.sha256(written).hexdigest() != digest:
        print("output verification failed: written file differs", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (dest, len(data), width, height, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
