# ADVANCES recall replay

Plan 128, Task 9. A verifier reads a replay triage packet over three past releases. The score counts kept `ADVANCES` lines that match a known cause. The ground truth below was written before the verifier ran.

## Step 1: the replay set and its ground truth

| Release | Bullet | Artifact | Commit | Status |
|---|---|---|---|---|
| 2.1.293 | 2.1.293#1: Claude Haiku 5.5 is now the default Haiku model | `agents/explore.md`, or another agent or skill that pins `model: haiku` | not found by `git log -S` | Cause confirmed from the plan record (haiku alias moved), commit not found |
| 2.1.304 | none found | none | `git log -S` finds no repo change tied to a 2.1.304 bullet | **Not confirmable.** The plan record names `--strict-mcp-config`, but the changelog packet has no such bullet. |
| 2.1.345 | 2.1.345#69: worktree sessions and subagents refusing ordinary Bash commands, such as loops and `source` | `skills/using-git-worktrees/SKILL.md` | `c90952c` | Confirmed: the commit edited the skill's Step 0 text because git forms now run in a worktree |

Replacement rule (plan Task 9 Step 1): a release with no such commit is replaced by one found the same way. No replacement was found in the time spent, so 2.1.304 stays in the packet and counts as unscored. The bar is applied to the two confirmable releases, and a hit on 2.1.304 would be reported as extra evidence only.

## Run

- Packet: a triage replay over 2.1.293, 2.1.304 and 2.1.345, built at head release 2.1.347 (`packets --triage --replay`).
- First verifier dispatch: the `cc-guide-verifier` agent type. It returned no `ADVANCES` row at all. The session had loaded the agent file before Task 8's patch changed it, so that run used the old contract. It is discarded.
- Second dispatch: a general-purpose agent (sonnet) told to read `.claude/agents/cc-guide-verifier.md` as its contract and follow it. It had the same three tools (Read, Grep, Glob). This is a stand-in for a session started in the worktree. The result below comes from this run.
- Settle: `cli.py settle <packet>` printed no commands and no unparseable lines (26 items answered, 3 of 3 releases covered, 0 quotes not found). It kept two `ADVANCES` lines.
- Cost: about $0.10 for the run (192k tokens, sonnet). It is not measured to the cent.

## Score

| Release | Ground-truth bullet and artifact | Kept `ADVANCES` line | Result |
|---|---|---|---|
| 2.1.293 | 2.1.293#1, `agents/explore.md` or another haiku pin | 2.1.293#1 to `agents/explore.md` | **Hit** |
| 2.1.304 | not confirmable | none | not scored |
| 2.1.345 | 2.1.345#69, `skills/using-git-worktrees/SKILL.md` | 2.1.345#8 to `hooks/README.md`, a different bullet | **Miss** |

Hits: 1 of 2 confirmable releases (1 of 3 counting 2.1.304). The bar is 2 of 3. **The bar is not met.**

For the miss, the verifier read 2.1.345#69 as a `TOUCHES` row on the guide section `subagents.worktrees`. It named no repo file for it. The verifier's one `ADVANCES` line for 2.1.345 names a hook-input change, which has no known commit behind it, so it is not a hit.

The `ADVANCES` line for 2.1.345#8 is plausible but unconfirmed. It is extra evidence that the row format works, not a hit.

## Reading

The row format, the settle checks and the replay packet all work. The recall is low. A verifier given a packet of about 90 bullets reports few `ADVANCES` lines, and it ties a bullet to a guide section first. The cost of a miss is small: an `ADVANCES` line is advisory, and the move's triage still reads every bullet. A follow-up could tighten the verifier contract wording, so that a bullet which changes a behavior the repo works around gets an `ADVANCES` line as well as a `TOUCHES` row.

## Ruling on the bar

The owner delegated this decision on 2026-12-15 and did not answer a push notice within 5 minutes. Ruling: go on to Task 10. The `ADVANCES` row is advisory and holds nothing, and the move's triage still reads every bullet. If the recall stays low in real use, tighten the verifier contract wording. The owner can overturn this in the diff review.
