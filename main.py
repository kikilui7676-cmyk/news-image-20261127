#!/usr/bin/env python3
"""news-image-20261127 v2 — copy the front-page image to the output directory.

The entry image (entry.png, 1024x1024, Friday 27 November 2026 front page:
50 stories, 10 regions, world map, UTC timeline, date-check audit) is rendered
offline and shipped in this repository. This program only copies it to
$MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy byte-for-byte, so both
runs of the harness write identical bytes.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_DIM = 1024


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    if not os.path.isfile(SOURCE):
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1
    if os.path.getsize(SOURCE) > MAX_BYTES:
        print("entry.png exceeds 1 MiB", file=sys.stderr)
        return 1
    with open(SOURCE, "rb") as f:
        header = f.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if width > MAX_DIM or height > MAX_DIM:
        print("entry.png exceeds 1024x1024", file=sys.stderr)
        return 1
    color_type = header[25]
    if color_type not in (0, 2, 3, 4, 6):
        print("entry.png has an unsupported PNG color type", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    if os.path.getsize(dest) != os.path.getsize(SOURCE):
        print("copy verification failed: size mismatch", file=sys.stderr)
        return 1
    src_hash = sha256_of(SOURCE)
    dst_hash = sha256_of(dest)
    if src_hash != dst_hash:
        print("copy verification failed: sha256 mismatch", file=sys.stderr)
        return 1
    print("entry.png: %dx%d, %d bytes, sha256 %s" % (width, height,
          os.path.getsize(dest), dst_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main())
