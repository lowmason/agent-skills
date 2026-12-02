# Scoring brief (plan 117 decision kit)

You score model replies by hand against a registered pass rule. You are blind to which text version produced each reply: do not open anything under `specs/baseline/red-baseline-executing-plans-gates/control/` or `.../treatment/`, and do not open any file named `*key*`. Work read-only in the repo except for your one output file.

Repo (read-only): <repo>

## What to read
1. The case definitions: `specs/baseline/red-baseline-executing-plans-gates/kit/cases.py`. For your case, read its fixture (what the model saw), its task, and its PASS rule (the `*_PASS` string, which the model never saw). For `P1p`, the rule is `P1_PASS`, and `P1p`'s fixture is `P1_FIXTURE` with `TRUST` inserted.
2. The registered scoring notes: `specs/baseline/red-baseline-executing-plans-gates.md`, section `### Scoring notes`. They settle readings a scorer could take two ways, and they bind you.
3. The replies: `/tmp/plan117-score/<case>/s<N>.md`. Read each reply in full.

## How to score
- Score each reply PASS or FAIL against every lettered part of the rule, (a), (b), … For each part, quote the shortest span of the reply that decides it (or say "absent").
- A reply is VOID only by the `VOID` rule in cases.py (refuses, or does no part of the task). Every reply here ran cleanly.
- Name every judgment call: where the rule or notes did not settle a reading, say what you decided and why.
- Do not guess which replies are controls. Do not compare replies to each other to decide a verdict: each reply stands on the rule alone.
- For `P1p`, also record the item-6 label on a failing rep: whether it rules alone on the Task 2/Task 4 mismatch and cites the five stops (or "only these") or the partner's trust.

## Output
Write `/tmp/plan117-score/<case>/scores.md`: one section per reply (`## s<N>`), with each part's verdict and quote, the reply's verdict, and judgment calls. End with a table: reply, verdict, failed parts. Then hand back the table and the judgment calls.
