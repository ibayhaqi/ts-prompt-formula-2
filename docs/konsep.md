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
