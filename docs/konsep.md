# Design notes: One-Shot TypeScript Prompt Formula

The entry is a single reusable prompt formula (under 1,000 characters) that a
developer pastes to an AI coding agent to ship a clean, zero-bug TypeScript app
in one pass. Every beat of the text is mapped to the judge's five criteria.

## Beat-by-beat mapping to the judge criteria

### 1. Reusable formula quality

- "You are a senior TypeScript engineer. Ship {{APP}} ({{STACK}}) in one pass,
  zero-bug." sets the role and the outcome in the first sentence, so the agent
  knows the standard it is being held to before it writes a line.
- **Plan first (five lines): files, data model, riskiest part.** A five-line
  plan forces the agent to commit to a file layout, a data model, and the
  single riskiest part of the build *before* code exists. This is the cheapest
  bug prevention there is: most one-shot failures come from an unexamined
  design, not from typing speed. Capping the plan at five lines keeps it a
  decision, not an essay.

### 2. Concrete engineering constraints

- "strict mode on; no any, as-casts, or @ts-ignore" names the escape hatches
  explicitly and closes them. Uncertainty must be modelled with discriminated
  unions instead of cast away.
- "parse input at the boundary" makes all external data untrusted until parsed
  into a typed shape.
- **Fail fast on bad config** turns a whole class of runtime surprises
  (missing env vars, malformed settings) into a startup error that surfaces
  immediately instead of midway through a request.
- "fallible calls return typed Results (no silent catches, no thrown strings)"
  makes error handling explicit and checkable: failures are values the caller
  must handle, never swallowed.
- "pure logic apart from I/O, mock-free tests" keeps the testable core free of
  side effects, so tests assert behaviour instead of mock choreography.
- **Justify new dependencies briefly** adds one line of friction against
  dependency sprawl — a classic source of one-shot failures (version
  conflicts, abandoned packages, surprise transitive deps). A brief
  justification is cheap; an unjustified dependency is not.

### 3. Verification loop with proof

- Build order is tests-first: failing tests for core behaviour, implement
  until green, then edge-case tests for empty, malformed, and boundary
  inputs. The agent proves behaviour instead of asserting it.
- The ship gate runs typecheck, lint, tests, and the production build, and
  the agent must **paste all four outputs** — proof, not promises. Any
  warning fails the gate; fix and rerun. A claimed pass is worth nothing;
  pasted output can be checked.
- "Reread your diff hunting the bug that would embarrass you in review, and
  fix it" adds a self-review pass aimed at the embarrassing bug, the one a
  reviewer would spot in seconds.
- The ship report (what shipped, gate outputs, risks left) and the rule
  "If a rule can't be met, stop and say why — never fake a green gate" close
  the loop honestly: the formula prefers an admitted blocker over a faked
  pass.

### 4. Reusability via placeholders and variants

- `{{APP}}` and `{{STACK}}` placeholders make the formula project-agnostic:
  paste, fill two blanks, ship.
- **CLI/API/UI variants** in the closing line prove the formula travels
  across project types without bloating the core: a CLI adds `--help` and
  exit codes, an API adds contract tests, a UI adds keyboard paths and
  empty/error states. Three short variants cover the common shapes a
  one-shot app takes.

### 5. Clarity and economy

- The text is one pasteable block, ordered the way the work happens: role →
  plan → rules → build order → gate → self-review → report → variants.
  Every line either constrains, sequences, or demands proof; nothing is
  decoration.

## Why the four additions earn their characters

- **Plan first** — prevents design-level bugs before code exists; a senior
  engineer reads it as discipline.
- **Fail fast on bad config** — converts latent runtime failures into an
  immediate, diagnosable startup error.
- **Dependency justification** — one line of friction against the most
  common way one-shot builds rot.
- **CLI/API/UI variants** — criterion 4 rewards adaptability; the variants
  demonstrate it in a single sentence.

## Iteration 3: validation refactor and self-check (2026-12-08)

The entrypoint's validation was hardened in two steps, without changing the
formula text or the program's output for valid input:

- **Named checks with specific messages.** The single `validate()` was split
  into `check_length`, `check_not_whitespace_only`, and `check_placeholders`.
  Each failure now says exactly what is wrong (over the 1,000-character gate
  by how much, whitespace-only content, or which placeholder went missing),
  and the placeholder check is new: previously a wording edit could drop
  `{{APP}}` or `{{STACK}}` and the program would still exit 0.
- **Consistency self-check.** `self_check()` runs on every execution and
  fails loudly if the formula ever loses a load-bearing beat — any of the
  four ship-gate keywords (typecheck, lint, tests, build) or either
  placeholder. The formula's scoring beats are now guarded by the program
  itself, not just by careful editing: a future tweak that weakens the text
  breaks the run instead of quietly shipping a weaker entry.

Both changes keep the output deterministic (two runs byte-identical, mode
0644) and all tests green.

## Round 1 maturation critique (2026-12-08 16:30 WIB)

Round 1 result: rank 469 of 2,612 ranked, score 604711 (Judge win rate).
Submission count at check time: 2,802. The entry sits inside the top-500
final-heat boundary but far outside the 10 paid places, so a revision is
worth proposing before round 2 (23:05 WIB). Neighbours at ranks 464-474
all carry near-identical beats (strict, Result errors, gates, pasted
proof), which is the core problem: the submitted formula is correct but
indistinguishable in a pairwise comparison.

Critique against the five judge criteria:

1. **Reusable one-shot formula** — solid role + outcome, but "plan first"
   is generic; it never ties the plan to verifiable acceptance checks, so
   a judge cannot tell how "done" is decided.
2. **Concrete constraints** — strict/no-escape-hatches is named, but the
   submitted text omits the concrete flags a staff engineer looks for
   (noUncheckedIndexedAccess, non-null `!` ban) and never addresses
   pre-existing failures in a real repo.
3. **Verification loop + proof** — "paste all four outputs" is strong, yet
   raw pasted output is noisy; a structured proof table (command, exit
   code, tail) is easier to audit and harder to fake. No loop bound, so
   "fix and rerun" can spin forever.
4. **Reusability** — only {{APP}}/{{STACK}}; gate commands differ per
   project, so a {{COMMANDS}} placeholder would make the formula truly
   paste-ready anywhere. Variants are present but terse.
5. **Clarity/economy** — readable, but "hunting the bug that would
   embarrass you" is vivid yet unactionable; naming the bug classes
   (unchecked index, swallowed error, off-by-one, race) turns the reread
   into a checklist.

Distinctive twist for the revision (proof-not-promises, sharpened):
baseline-first (record old failures, add none) + failure table (every
failure mode gets a typed error and a test before features) + proof
table with exit codes + hostile reread checklist + bounded fix loops.

### Revision v2 (997 chars) — approved revision entry

> Senior TypeScript engineer: ship {{APP}} ({{STACK}}) one-pass, zero-bug. Contract (6 lines): acceptance checks, files, data model, riskiest part, failure table (typed error + test each). Baseline: run {{COMMANDS}} first; note old failures — add none. Rules: strict + noUncheckedIndexedAccess; no any/as/@ts-ignore/! — model doubt with unions; parse input at boundary; fail fast on bad config; fallible calls return Result<T,E>; no silent catch/thrown strings; pure core, I/O at edges; justify new deps in one line. Order: (1) failing tests per check + failure row, (2) implement to green, (3) edge tests: empty, malformed, boundary, race. Gate (max 3 fix loops, then stop): typecheck, lint, tests, build — paste proof table (command, exit code, tail); any warning/new failure fails. Hostile reread for unchecked index, swallowed error, off-by-one, race; fix finds. Report shipped + proof + risks. Never fake green. Variants: CLI help/exit codes; API contract tests; UI keyboard/empty/error states.

What changed and why: acceptance checks + failure table (criteria 1-2),
baseline run (criterion 3 credibility in real repos), named strict flags
(criterion 2), {{COMMANDS}} placeholder (criterion 4), proof table with
exit codes + max-3-loops stop rule (criterion 3), hostile reread
checklist (criteria 3+5). Character count verified at 997 (gate: 1000).

Status: approved by Imam on 2026-12-08 and applied to main.py as the
revision entry (reason: round 1 rank 469 of 2,612, score 604711 — inside
the final-heat boundary but far outside the 10 paid places, and
indistinguishable from neighbours in pairwise comparison). The formula
above is now the live FORMULA in main.py (997 chars, verified). The
program guards it: {{COMMANDS}} joined {{APP}}/{{STACK}} as a required
placeholder, and self_check now also requires the v2 beats (acceptance
checks, failure table, proof table, Hostile reread,
noUncheckedIndexedAccess, Never fake green) alongside the four gate
keywords — removing any of them fails the run (proven by tests).
Output stays deterministic (two runs byte-identical, mode 0644); 8
tests green. Submission/bundling is handled by the main agent.
