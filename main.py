#!/usr/bin/env python3
"""Toddler's One-Line Negotiation.

Scores a small set of original toddler negotiation drafts against the
judging criteria and writes the winner to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when that is set). Standard library only,
fully deterministic: the same bytes on every run.

Scoring, mapped to the judge's brief:
- toddler voice: short simple words, short sentences, a repeated key
  word (the rhythm of a small child insisting), no adult abstractions;
- joke lands on one read: a concrete negotiation anchor up front and a
  short payoff clause at the very end;
- freshness: the parent's rule treated as a contract with a loophole
  (already done / just / same / counted), stock phrases penalised;
- one line, no padding: the 1-120 character gate is enforced first and
  lengths in the 70-95 sweet spot score highest.
"""

import os
import re
from collections import Counter

DRAFTS = (
    "I already did bedtime yesterday. That was the bedtime. Tonight is just nighttime.",
    "I did one bite of broccoli. It's done. Bites don't have brothers, so no more bites.",
    "One more story isn't more if it's the same story. It's just the story, again-ing.",
    "I'm not sleepy. My eyes are closing to practice for tomorrow.",
    "You said five more minutes ages ago. I counted. We're in extra minutes now, so I win.",
    "I'll go to bed when Bear goes to bed, and Bear is wide awake because nobody tucked his ears in.",
)

ANCHORS = {"broccoli", "bedtime", "story", "bed", "minutes", "bear", "bite"}
LOOPHOLES = {"already", "done", "just", "same", "counted", "one"}
PAYOFFS = {"brothers", "nighttime", "again-ing", "tomorrow", "win", "ears"}
ADULT_WORDS = {"practice", "negotiating", "extra", "because", "closing"}
STOCK_PHRASES = ("not sleepy", "five more minutes", "one more story")
LONG_OK = {"broccoli", "bedtime", "nighttime", "yesterday", "brothers"}


def words(line: str) -> list[str]:
    return re.findall(r"[a-z]+(?:-[a-z]+)?", line.lower())


def score(line: str) -> float:
    """Deterministic judge-criteria score; -inf when the gate fails."""
    if not (1 <= len(line) <= 120) or not line.strip() or "\n" in line:
        return float("-inf")
    ws = words(line)
    if not ws:
        return float("-inf")
    total = 0.0

    # One line, no padding: sweet-spot length, tapering outside it.
    total += 20.0 - abs(len(line) - 82) * 0.25

    # Toddler voice: mostly short words, short sentences, repetition.
    total += 14.0 * (sum(1 for w in ws if len(w) <= 5) / len(ws))
    sentences = [s for s in re.split(r"[.!?]", line) if s.strip()]
    avg_sentence = len(ws) / max(1, len(sentences))
    total += max(0.0, 10.0 - abs(avg_sentence - 6.0) * 1.5)
    repeats = Counter(w for w in ws if len(w) >= 3)
    total += 3.0 * min(3, max(repeats.values()) - 1)
    total -= 2.5 * sum(1 for w in ws if w in ADULT_WORDS)
    total -= 1.5 * sum(1 for w in ws if len(w) > 8 and w not in LONG_OK)

    # One-read joke: concrete anchor early, payoff in the final words.
    if any(w in ANCHORS for w in ws[:6]):
        total += 6.0
    if any(w in PAYOFFS for w in ws[-6:]):
        total += 8.0

    # Fresh angle: contract-loophole logic, stock phrasing penalised.
    total += 2.0 * len(LOOPHOLES & set(ws))
    if "no more" in line.lower():
        total += 3.0
    total -= 5.0 * sum(1 for p in STOCK_PHRASES if p in line.lower())
    return total


def pick() -> str:
    # max() keeps the first draft on a tie, so selection is stable.
    return max(DRAFTS, key=score)


def main() -> None:
    line = pick()
    if not (1 <= len(line) <= 120) or not line.strip() or "\n" in line:
        raise SystemExit("entry line fails the 1-120 character one-line gate")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(line)


if __name__ == "__main__":
    main()
