# Plan 140 development resource decision (owner, 2026-12-19)

> **Publication copy.** Private details omitted. Original document SHA-256 `5929e446fcd86d0e4c90a54401193881201e408c2f8c2c9283da1ef8a02c3d34`. Use the approved originals for identity checks. This copy grants no execution authority.

> Approve all six recommendations. Record the decision separately and conduct the read-only Plan 140 development-resource inventory. Maintain Option D and preserve all gates and pins. No setup, container launches or probes. Stop for review.

This record follows the approved private readiness handoff and the read-only assessment. [Plan 140](plans/140-plan-139-qualification-utility-design.md) remains unchanged at SHA-256 `7ab97c79736cdd129a12e94504015437c476855cff47bf97f5afdc3fc92b0fac`. Its D1–D12 and Global Constraints apply.

## Six approved recommendations

1. Resolve the bootstrap architecture through an independent disposable offline environment for synthetic utility development. Keep actual Linux enforcement verification and the [Tart qualification exercise](plan-139-tart-setup-and-qualification.md) separate. The utility cannot authorize its own development.
2. Designate the future branch `codex/140-qualification-utility` at exactly `bdd831afdafa7d6a61fb6fa816f7699d4e3e1ae1`, in the separately designated worktree. Designation only. Keep the planning records in `codex/136-diagnostics` and the [Plan 139 checkout](plan-139-scope-and-worktree-decision.md#2-future-execution-checkout) reserved separately. No substitution of a moving ref or reuse of another checkout.
3. Consider existing Docker Desktop resources first. Accept a simpler native development boundary only if independently verified against the same requirements. Neither environment is accepted by this decision.
4. Retain Python 3.13, the [five approved wheel candidates](plan-139-acquisition-manifest.md#proposed-wheel-inventory), Git and SQLite. Prefer verified local resources. Preserve the [acquisition conditions](plan-139-acquisition-and-tooling-decision.md), including independent checksum verification.
5. Authorize only a read-only inventory of relevant local image, dependency and reviewer configuration metadata. Report available, missing and unverified resources in chat. No setup, launches, probes, downloads or access to private evidence.
6. Keep separate owner authority for environment preparation, effective enforcement verification, checkout creation and actual TDD work including fixtures and tests. Require the private binding and independent restricted review arrangements before reliance.

## Stop boundary

**Verdict — BLOCKED. Failed — checkout creation, runtime and isolation verification, restricted review access, private binding and execution authority remain outstanding.** No task starts. Historical and successor pins, Option D, Path B and [all preserved boundaries](plan-139-scope-and-worktree-decision.md#remaining-boundaries) remain unchanged. No provisioning, qualification, implementation, registration, evaluation, transfer, spending, commits, deployment or cleanup. Stop for owner review.
