#!/usr/bin/env python3
"""The Dog Reviews the Mailman — one-line review writer.

Writes a single funny one-line review that a dog gives the mailman to
/output/entry.txt. Gate: UTF-8 text, 1 to 200 characters, not only
whitespace. Stdlib only; no network, no files outside this repo.

The review is 95 chars, leaving a 105-char margin under the 200-char
gate, so the gate passes with room to spare.

The winning line came out of a 7-candidate tournament scored on
specificity / surprise / freshness. The winner is the dog's own
grievance: mail arrives addressed to everyone in the house except him.
"""

import argparse
import sys
from pathlib import Path

REVIEW = (
    "He brings envelopes addressed to people who live here "
    "and never once one addressed to Good Boy."
)

CANDIDATES = [
    # (line, specificity, surprise, freshness)
    ("Five stars. He comes every day, lets me bark at him for free, "
     "and never once tries to pet the wrong dog.", 4, 3, 3),
    ("He knocks twice, slides paper through my door like a bribe, "
     "and runs before I can file a complaint with my teeth.", 4, 4, 4),
    ("One star. He delivers my neighbour's packages to my house "
     "and expects me to guard them for free.", 4, 3, 3),
    ("He rings the bell, I do my job, he leaves. Ten years, no raise, "
     "no treats, and he still expects a wag.", 5, 4, 4),
    (REVIEW, 4, 5, 5),
    ("Every day he walks up my driveway like he owns it, drops paper "
     "in a box, and runs. I have filed 400 complaints. All barking.",
     4, 4, 4),
    ("He smells of every dog on the street and still walks up to my "
     "gate like we are friends. One star. Would sniff again.", 4, 4, 4),
]


def check(text: str) -> list[str]:
    """Return a list of gate failures; empty means the line is valid."""
    problems = []
    if not (1 <= len(text) <= 200):
        problems.append(f"length {len(text)} outside 1-200 chars")
    if not text.strip():
        problems.append("line is only whitespace")
    if "\n" in text.strip():
        problems.append("line must be a single line")
    return problems


def write_entry(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(REVIEW, encoding="utf-8")
    return target


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="/output",
                        help="directory to write entry.txt into")
    parser.add_argument("--check", action="store_true",
                        help="validate the review against the gate and exit")
    parser.add_argument("--self-test", action="store_true",
                        help="write to a temp dir and verify bytes match")
    parser.add_argument("--tournament", action="store_true",
                        help="print the candidate tournament table")
    args = parser.parse_args(argv)

    if args.tournament:
        for i, (line, spec, surp, fresh) in enumerate(CANDIDATES, 1):
            total = spec + surp + fresh
            mark = " <-- winner" if line == REVIEW else ""
            print(f"{i}. {spec}/{surp}/{fresh} = {total:2d} "
                  f"({len(line)} chars) {line}{mark}")
        return 0

    if args.check:
        problems = check(REVIEW)
        print(f"review: {REVIEW}")
        print(f"chars: {len(REVIEW)}, bytes: "
              f"{len(REVIEW.encode('utf-8'))}, "
              f"gate margin: {200 - len(REVIEW)} chars")
        if problems:
            print("INVALID: " + "; ".join(problems))
            return 1
        print("VALID: within the 1-200 char gate")
        return 0

    if args.self_test:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            target = write_entry(Path(tmp))
            back = target.read_text(encoding="utf-8")
            assert back == REVIEW, "round-trip mismatch"
            assert not check(back), "gate failed on written file"
        print("self-test OK: entry.txt round-trips byte-identical")
        return 0

    problems = check(REVIEW)
    if problems:
        print("INVALID: " + "; ".join(problems), file=sys.stderr)
        return 1
    target = write_entry(Path(args.output_dir))
    print(f"wrote {target} ({len(REVIEW)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
