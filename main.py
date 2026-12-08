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


def validate(text: str) -> None:
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"formula must be 1-1000 characters, got {len(text)}")
    if not text.strip():
        raise ValueError("formula must not be only whitespace")


def main() -> int:
    validate(FORMULA)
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
