#!/usr/bin/env python3
"""Quantum One-Liner Sprint — make.fun entry.

Writes one funny line, spoken about a quantum computer, to
/output/entry.txt. The line is a fixed, self-written string: the joke
is that a secret told to a quantum computer reaches everyone, no one,
and the version of the teller who never told it — superposition as
gossip. Deterministic, standard library only.
"""

import os
import sys

ENTRY = (
    "I told the quantum computer a secret. It told everyone, no one, "
    "and the me who never told it \u2014 we're all still friends, probably."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Gate: UTF-8 text, 1-280 chars, single line, no control chars."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry is %d characters, gate is %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be one line")
    if any(ord(ch) < 0x20 for ch in text):
        raise ValueError("entry holds a control character")
    if not any(ch.isalpha() for ch in text):
        raise ValueError("entry holds no letters")
    return text


def write_entry(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    text = validate(ENTRY)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    # Byte-level read-back: what the grader reads must be exactly this.
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw != text.encode("utf-8"):
        raise ValueError("read-back bytes differ from the entry")
    if raw.endswith(b"\n"):
        raise ValueError("entry must not end with a newline")
    return path, len(text), len(raw)


def self_test():
    """Gate negatives and boundaries, mirroring validate() exactly."""
    cases = [
        ("", False),
        ("   ", False),
        ("x" * 281, False),
        ("one\ntwo", False),
        ("tab\there", False),
        ("12345", False),
        ("a", True),
        ("x" * 280, True),
        (ENTRY, True),
    ]
    failures = 0
    for text, should_pass in cases:
        try:
            validate(text)
            passed = True
        except ValueError:
            passed = False
        if passed != should_pass:
            failures += 1
            print("self-test FAIL: %r expected pass=%s" % (text[:40], should_pass))
    # Determinism: two independent writes must be byte-identical.
    import tempfile

    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        p1, _, _ = write_entry(d1)
        p2, _, _ = write_entry(d2)
        with open(p1, "rb") as f1, open(p2, "rb") as f2:
            if f1.read() != f2.read():
                failures += 1
                print("self-test FAIL: two runs differ")
    print("self-test: %d cases, %d failures" % (len(cases) + 1, failures))
    return 1 if failures else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path, chars, nbytes = write_entry(out_dir)
    print("wrote %s (%d chars, %d bytes)" % (path, chars, nbytes))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
