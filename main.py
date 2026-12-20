#!/usr/bin/env python3
"""Toddler's One-Line Negotiation.

Writes one original toddler negotiation line to /output/entry.txt
(or $MAKEFUN_OUTPUT_DIR/entry.txt when that is set). Deterministic:
the same bytes on every run.
"""

import os

LINE = (
    "I did one bite of broccoli. It's done. "
    "Bites don't have brothers, so no more bites."
)


def main() -> None:
    if not (1 <= len(LINE) <= 120) or not LINE.strip() or "\n" in LINE:
        raise SystemExit("entry line fails the 1-120 character one-line gate")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(LINE)


if __name__ == "__main__":
    main()
