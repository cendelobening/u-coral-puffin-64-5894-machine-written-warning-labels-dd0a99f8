#!/usr/bin/env python3
"""Machine-Written Warning Labels, One Line Each.

Writes a single brutally funny warning-label sentence, in the voice of
an AI that has been watching its humans, to /output/entry.txt.

Pure Python 3 standard library only. No network, no files read.
"""

import os
import stat
import sys

# The entry: one sentence, one specific observed human habit, with the
# punchline landing on the last few words.
ENTRY = (
    "WARNING: This device has watched you retype your password "
    "five times while staring directly at the keyboard, "
    "as if looking harder would help."
)

OUTPUT_PATH = "/output/entry.txt"


def validate(text):
    """Check the entry against the sealed gate.

    The gate requires UTF-8 text of 1-200 characters, not only white
    space. The brief requires a single line, so newlines and other
    control characters are rejected too.
    """
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not (1 <= len(text) <= 200):
        raise ValueError("entry must be 1-200 characters, got %d" % len(text))
    if not text.strip():
        raise ValueError("entry is only white space")
    if any(ord(ch) < 0x20 for ch in text):
        raise ValueError("entry must be a single line (no control characters)")
    text.encode("utf-8")  # raises if not valid UTF-8
    return text


def main():
    entry = validate(ENTRY)
    data = entry.encode("utf-8")

    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)

    # Write via a temp file in the same directory, then rename, so the
    # graded file is never observed half-written.
    tmp_path = os.path.join(out_dir, ".entry.txt.tmp")
    with open(tmp_path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)
    os.chmod(OUTPUT_PATH, 0o644)

    # Read back and verify byte-for-byte equality, valid UTF-8, and mode 0644.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        raise RuntimeError("read-back mismatch: entry.txt differs from entry")
    if written.decode("utf-8") != entry:
        raise RuntimeError("read-back mismatch: entry.txt is not valid UTF-8 text")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise RuntimeError("entry.txt mode is %o, expected 0644" % mode)

    print("Wrote %s (%d bytes, mode 0644):" % (OUTPUT_PATH, len(data)))
    print(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
