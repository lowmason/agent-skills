# Plan 139 qualification utility decision (owner, 2026-12-18)

> Approve the exact Plan 139 qualification utility design and all six defaults. Record the decision separately and use $writing-plans to draft the TDD implementation plan. Maintain Option D and preserve all gates and pins. Stop for review.

The owner approves the exact [minimal qualification utility design](plan-139-qualification-utility-design.md) at SHA-256 `60272b5921fb58dd6adce3b48dcabde748525261912be4d5de15dea77af7f144`. This record resolves the draft label without changing the design.

## Six approved defaults

1. Use one trusted host coordinator, one trusted guest supervisor and one unprivileged inert workload.
2. Keep one private host-side SQLite history with one writer and one request in flight.
3. Make the receipt the entire inert effect. Commit delivery and consumption together.
4. Investigate restricted bidirectional serial communication first, separating control from observation. Suitability and exclusive ownership require evidence.
5. Bind admission to distinct instance, attempt and operation identities. Require fresh authority and preserve consumed operations across reset.
6. Combine guest launch and observation in the trusted supervisor. Keep operating-system enforcement independent of the workload and retain separately restricted technical acceptance.

## Limits

Only this record and a [draft TDD plan](plans/140-plan-139-qualification-utility-design.md) are authorized. No execution authority follows. The [acquisition and tooling decision](plan-139-acquisition-and-tooling-decision.md), [exercise decision](plan-139-tart-setup-and-qualification-decision.md) and [all preserved boundaries](plan-139-scope-and-worktree-decision.md#remaining-boundaries) continue. Maintain Option D, Path B, historical and successor pins, evidence, handoffs, worktrees and frozen allocations.

**Verdict — BLOCKED. Failed — B139-2 partial, B139-3 unqualified, B139-4 unaccepted.** No acquisition, setup, provisioning, probes, fixtures, testing of the utility, evidence access, qualification, worktree creation, reassessment, implementation, registration, evaluation, transfer, spending, commits, deployment or cleanup. Stop for owner review.
