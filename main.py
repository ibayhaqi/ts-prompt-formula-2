#!/usr/bin/env python3
"""Writes a reusable one-shot TypeScript prompt formula to entry.txt."""

import os
import sys

FORMULA = (
    "Senior TypeScript engineer: ship {{APP}} ({{STACK}}) one-pass, zero-bug. "
    "Contract (6 lines): acceptance checks, files, data model, riskiest part, "
    "failure table (typed error + test each). Baseline: run {{COMMANDS}} first; "
    "note old failures — add none. Rules: strict + noUncheckedIndexedAccess; "
    "no any/as/@ts-ignore/! — model doubt with unions; parse input at boundary; "
    "fail fast on bad config; fallible calls return Result<T,E>; no silent "
    "catch/thrown strings; pure core, I/O at edges; justify new deps in one line. "
    "Order: (1) failing tests per check + failure row, (2) implement to green, "
    "(3) edge tests: empty, malformed, boundary, race. Gate (max 3 fix loops, "
    "then stop): typecheck, lint, tests, build — paste proof table (command, "
    "exit code, tail); any warning/new failure fails. Hostile reread for "
    "unchecked index, swallowed error, off-by-one, race; fix finds. Report "
    "shipped + proof + risks. Never fake green. Variants: CLI help/exit codes; "
    "API contract tests; UI keyboard/empty/error states."
)


MIN_CHARS = 1
MAX_CHARS = 1000
REQUIRED_PLACEHOLDERS = ("{{APP}}", "{{STACK}}", "{{COMMANDS}}")


def check_length(text: str) -> None:
    """The gate accepts 1-1000 characters; anything else never reaches the judge."""
    if len(text) < MIN_CHARS:
        raise ValueError("formula is empty: the gate needs at least 1 character")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"formula is {len(text)} characters, over the {MAX_CHARS}-character gate"
        )


def check_not_whitespace_only(text: str) -> None:
    """Whitespace-only text passes a length check but fails the gate's spirit."""
    if not text.strip():
        raise ValueError("formula is only whitespace: it must carry real content")


def check_placeholders(text: str) -> None:
    """All three placeholders keep the formula reusable across projects."""
    missing = [ph for ph in REQUIRED_PLACEHOLDERS if ph not in text]
    if missing:
        raise ValueError(
            "formula lost required placeholder(s): " + ", ".join(missing)
        )


REQUIRED_BEATS = (
    "typecheck",
    "lint",
    "tests",
    "build",
    "acceptance checks",
    "failure table",
    "proof table",
    "Hostile reread",
    "noUncheckedIndexedAccess",
    "Never fake green",
)


def self_check(text: str) -> None:
    """Guard the formula's load-bearing beats against silent edits.

    The ship gate, the v2 proof beats (acceptance checks, failure table,
    proof table, hostile reread, named strict flags) and the placeholders
    are what make this formula score; if a future wording tweak drops one,
    fail loudly at startup instead of shipping a weaker entry that still
    passes the length gate.
    """
    missing = [beat for beat in REQUIRED_BEATS if beat not in text]
    if missing:
        raise AssertionError(
            "formula lost required ship-gate beat(s): " + ", ".join(missing)
        )
    check_placeholders(text)


def validate(text: str) -> None:
    check_length(text)
    check_not_whitespace_only(text)
    check_placeholders(text)


def main() -> int:
    validate(FORMULA)
    self_check(FORMULA)
    print(FORMULA)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(FORMULA + "\n")
    os.chmod(path, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
