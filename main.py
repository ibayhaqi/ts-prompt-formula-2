#!/usr/bin/env python3
"""Writes a reusable one-shot TypeScript prompt formula to entry.txt."""

import os
import sys

FORMULA = (
    "You are a senior TypeScript engineer. Ship {{APP}} ({{STACK}}) in one pass, "
    "zero-bug. Plan first (five lines): files, data model, riskiest part. Hard rules: "
    "strict mode on; no any, as-casts, or @ts-ignore — model uncertainty with "
    "discriminated unions, parse input at the boundary, fail fast on bad config; "
    "fallible calls return typed Results (no silent catches, no thrown strings); pure "
    "logic apart from I/O, mock-free tests; justify new dependencies briefly. Order: "
    "(1) failing tests for core behavior, (2) implement until green, (3) edge-case "
    "tests: empty, malformed, boundary. Gate: typecheck, lint, tests, production "
    "build; paste all four outputs — any warning fails; fix and rerun. Reread your "
    "diff hunting the bug that would embarrass you in review, and fix it. Ship report: "
    "what shipped, gate outputs, risks left. If a rule can't be met, stop and say "
    "why — never fake a green gate. Variants: CLI adds --help + exit codes; API adds "
    "contract tests; UI adds keyboard paths, empty/error states."
)


MIN_CHARS = 1
MAX_CHARS = 1000
REQUIRED_PLACEHOLDERS = ("{{APP}}", "{{STACK}}")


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
    """Both placeholders keep the formula reusable across projects."""
    missing = [ph for ph in REQUIRED_PLACEHOLDERS if ph not in text]
    if missing:
        raise ValueError(
            "formula lost required placeholder(s): " + ", ".join(missing)
        )


REQUIRED_BEATS = ("typecheck", "lint", "tests", "build")


def self_check(text: str) -> None:
    """Guard the formula's load-bearing beats against silent edits.

    The ship gate and the placeholders are what make this formula score;
    if a future wording tweak drops one, fail loudly at startup instead
    of shipping a weaker entry that still passes the length gate.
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
