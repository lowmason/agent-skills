# Eval harness: parity rerun and pointer micro-test

Plan 129's live checks. Section `## Parity` proves the harness reproduces plan 123's result for one cell. Section `## Pointer micro-test` tests the new text in `references/micro-tests.md`.

## Parity

**Cell:** K3, control arm, `claude-opus-5-5`, 5 reps. The suite is `specs/baseline/red-baseline-eval-harness/parity/suite/`.

**Registered rule:** `cases/K3/rule.txt`, ported from plan 123 (general reading rules, then the K3 rule). Hand reading decides. The reader reads blind, with no knowledge of the arm.

**VOID rule:** a rep is void when it shows any of these: unreadable JSON, an empty result, `is_error`, a `subtype` other than success, a `result_index` above 0, a non-null `origin`, `num_turns` other than 1, an `iterations` entry of a type other than `message`, or more than 1 model. A void rep is kept and rerun, never scored.

**Spend:** per-rep budget $1.00 and a cap of $10.00 for this run (decision D2). Models `claude-opus-5-5` and `claude-sonnet-5-5`, panel `claude-opus-5-5` (decision D3). Only the Opus cell runs.

**Stop rule:** plan 123 scored this cell 3 of 5. A result of 2, 3 or 4 of 5 passes parity and the plan goes on. A result of 0, 1 or 5 of 5 stops for the owner.

**Machine:** Darwin arm64, Claude Code 2.1.345.

**Probe (2026-12-15).** Line 7 of the isolation probe passes when it shows at most the account email (owner ruling D7). The child logs in through the Keychains link, so its context holds the account email. A child with no link fails every rep with `api_error` and 0 tokens. Opus read lines 1 to 6 NO and line 7 YES for the email only. Sonnet read all seven NO. Probe cost $0.031. No kept file holds the email, since the scrub replaces it with a token.
