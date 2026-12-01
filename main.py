"""Tiny Robot Coffee Buddy Art Jam entry.

Copies the AI-generated robot-buddy picture (entry.png, JPEG bytes under a
.png name, as the kit allows) to the grader's output directory, then
verifies the copy: it must be 1024x1024 pixels and no bigger than 1 MiB.
"""

import hashlib
import os
import shutil
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def _sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _jpeg_size(path: str) -> tuple[int, int]:
    """Return (width, height) of a JPEG file by reading its SOF marker."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG file")
    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker == 0xD9:  # EOI
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            pos += 2
            continue
        if pos + 4 > len(data):
            break
        seg_len = int.from_bytes(data[pos + 2:pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        pos += 2 + seg_len
    raise ValueError("no SOF marker found")


def verify_output(path: str) -> None:
    """Check the copied picture is 1024x1024 and no bigger than 1 MiB.

    Prints a one-line report; raises AssertionError when a check fails.
    """
    size = os.path.getsize(path)
    width, height = _jpeg_size(path)
    ok_dims = (width, height) == EXPECTED_SIZE
    ok_bytes = size <= MAX_BYTES
    print(f"verify: {width}x{height} "
          f"(1024x1024: {'ok' if ok_dims else 'FAIL'}), "
          f"{size} bytes (<= 1 MiB: {'ok' if ok_bytes else 'FAIL'})")
    assert ok_dims, f"bad dimensions: {width}x{height}"
    assert ok_bytes, f"file too big: {size} bytes"


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    assert _sha256(SRC) == _sha256(dst), "copy mismatch"
    verify_output(dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes, sha256 verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
