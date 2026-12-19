# Plan 139 Tart capability and acquisition decision (owner, 2026-12-18)

> Approve all six recommendations. Record the decision separately and draft the Plan 139 acquisition manifest and minimal qualification tooling determination. Maintain Option D and preserve all gates and pins. Documentation only. Stop for review.

These decisions adopt the six recommendations from the documentation-only capability assessment for the [approved Tart exercise](plan-139-tart-setup-and-qualification-decision.md). They select candidates for planning. No capability has been qualified.

1. Retain Tart 2.43.0. Prefer an existing verifiable clean local image. If acquisition is necessary, use the official Ubuntu Server 24.04.5 LTS ARM64 ISO.
2. Plan one bounded acquisition phase for installation media, authenticated system packages, verified standalone Python 3.13 and a complete pinned pytest wheel collection. Keep guest installation and qualification offline.
3. Start with host-only networking, guest restrictions and a private workload network namespace. Require evidence of effective isolation before acceptance.
4. Use systemd, AppArmor and Linux permissions. Restrict any separately scoped tooling to demonstrated admission, mediation or observation gaps.
5. Keep one private owner-controlled archive outside rollback. Investigate restricted serial capture first. Retain one clean baseline, one disposable instance at a time and one reset.
6. Pursue a fresh, separately restricted Codex CLI parent. Require verified enforcement and explicit authority for access to originals and processing of evidence.

## Authority

Only this record and drafts of the [manifest](plan-139-acquisition-manifest.md) and [tooling determination](plan-139-qualification-tooling.md) are authorized. Neither draft is approved. Preserve the [qualification decision](plan-139-offline-environment-qualification-decision.md) and [all scope and preservation boundaries](plan-139-scope-and-worktree-decision.md#remaining-boundaries), including Option D, Path B, both generations of pins and every separate review and operational gate.

**Verdict — BLOCKED. Failed — 3 open entry requirements.** B139-2 remains partial. B139-3 and B139-4 lack accepted evidence. No acquisition, setup, provisioning, probes, private evidence access, worktree creation, reassessment, development, registration, evaluation, transfer, spend, commits, deployment or cleanup. Stop for owner review.
