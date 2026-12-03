#!/usr/bin/env python3
"""Seven-Day Desk-Break Plan: write the plan to OUTPUT_PATH (default /output/entry.txt).

Pure standard library. The plan is a short English text (<=1000 characters)
for office workers: one routine per day, five minutes or less, no equipment,
covering stretches, eye rest, posture work and a breathing reset.
"""

import argparse
import os
import stat
import sys

PLAN = """Seven-Day Desk-Break Plan: 5 min/day, no equipment. Move gently; stop if it hurts.
Day 1 - Neck & eyes (9:30): chin tucks x10 (3s); ear-to-shoulder 20s/side; shoulder rolls x10; look out window 20s.
Day 2 - Shoulders (11:00): blade squeezes x10 (5s); arm circles x10 each way; hands back, lift chest 10s; slow breaths x5.
Day 3 - Eyes & posture (after lunch): 20-20-20 rule; slow blinks x10; palm eyes 30s; sit tall, feet flat, screen eye-level; breathe 4 in, 6 out, x5.
Day 4 - Back (15:00): seated twist 20s/side; chair cat-cow x8; stand, arms up 10s; shoulder rolls x10; box breathing x4.
Day 5 - Hips & legs (10:30): seated march x20; ankle circles x10/foot; calf raises x10; sit tall, chin tuck x5; slow breaths x5.
Day 6 - Hands & wrists (14:00): wrist circles x10 each way; prayer stretch 15s; finger spreads x10; shake hands 10s; gaze far 20s.
Day 7 - Full reset (16:00): neck rolls x5; shoulder rolls x10; seated twist 20s/side; stand tall, arms up, breathe in 4, out 6, x5; eyes far 20s."""

MAX_CHARS = 1000


def check_plan():
    """Validate the plan against the competition gate. Returns error string or None."""
    if not PLAN or not PLAN.strip():
        return "plan is empty or only whitespace"
    if len(PLAN) > MAX_CHARS:
        return "plan is %d characters, over the %d limit" % (len(PLAN), MAX_CHARS)
    try:
        PLAN.encode("utf-8")
    except UnicodeEncodeError as exc:
        return "plan is not valid UTF-8 text: %s" % exc
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the seven-day desk-break plan.")
    parser.add_argument("--check", action="store_true",
                        help="only validate the plan, do not write anything")
    parser.add_argument("--quiet", action="store_true",
                        help="do not print the plan to stdout")
    parser.add_argument("--list", action="store_true",
                        help="print plan metadata (days, characters, bytes) and exit")
    args = parser.parse_args(argv)

    error = check_plan()
    if error:
        print("error: %s" % error, file=sys.stderr)
        return 1

    if args.list:
        days = sum(1 for line in PLAN.splitlines() if line.startswith("Day "))
        print("days: %d" % days)
        print("characters: %d (limit %d)" % (len(PLAN), MAX_CHARS))
        print("bytes: %d" % len(PLAN.encode("utf-8")))
        print("minutes per day: 5 max, no equipment")
        return 0

    if args.check:
        print("plan OK: %d characters, %d bytes" % (len(PLAN), len(PLAN.encode("utf-8"))))
        return 0

    output_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    data = (PLAN + "\n").encode("utf-8")
    parent = os.path.dirname(output_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output_path, "wb") as fh:
        fh.write(data)
    os.chmod(output_path, 0o644)

    # Byte-for-byte read-back verification.
    with open(output_path, "rb") as fh:
        written = fh.read()
    if written != data:
        print("error: read-back mismatch: wrote %d bytes, read %d bytes"
              % (len(data), len(written)), file=sys.stderr)
        return 1
    mode = stat.S_IMODE(os.stat(output_path).st_mode)
    if mode != 0o644:
        print("error: output mode is %o, expected 644" % mode, file=sys.stderr)
        return 1

    if not args.quiet:
        print(PLAN)
    return 0


if __name__ == "__main__":
    sys.exit(main())
