# Plan 140 Tart-first development decision (owner, 2026-12-19)

> **Publication copy.** Private details omitted. Original document SHA-256 `671caaa7587ef250b338158c425915cb3d543c6ea1b19793b15c66f68795b99b`. Use the approved originals for identity checks. This copy grants no execution authority.

> Approve all six recommendations as planning defaults. Record the Tart-first decision and draft the bounded acquisition and baseline preparation proposal. Preserve Option D, Path B, all gates and pins. Documentation only. Stop for review.

This records the owner's revised platform choice and six planning defaults. It supersedes the Docker-first preference in item 3 of the [development resource decision](plan-140-development-resource-decision.md) and skips the proposed Docker daemon and image inventory. Preserve that earlier record at SHA-256 `5929e446fcd86d0e4c90a54401193881201e408c2f8c2c9283da1ef8a02c3d34`. Its checkout designation and separate authority requirements continue. No inventory authority is renewed.

## Six approved planning defaults

1. **Platform and guest source.** Use Tart first for Plan 140 synthetic development and as the prospective Plan 139 qualification platform. Prefer a verified clean local Ubuntu Server LTS ARM64 image. Otherwise propose the signed Ubuntu Server 24.04.5 LTS ARM64 installation medium. Consider Docker Desktop or native macOS only after a concrete Tart blocker and a separate decision. Require equivalent independently verified development restrictions.
2. **Runtime.** Retain Python 3.13, Git, SQLite and the [five approved wheel candidates](plan-139-acquisition-manifest.md#proposed-wheel-inventory). Verify the Linux runtime and artifacts independently.
3. **Acquisition.** Plan a bounded host-only window with explicit sources and artifacts, authenticated manifests, verified bytes, storage outside the repository and a $0 ceiling. Keep the guest offline. Separate acquisition from installation and preserve the [approved acquisition conditions](plan-139-acquisition-and-tooling-decision.md).
4. **Baseline.** Preserve one verified clean common baseline. Allow one disposable clone at a time under later authority. Never promote a development clone. For qualification, use a fresh clone from the clean baseline and separately bind the reviewed utility, policy and qualification reset point.
5. **Development restrictions.** Independently enforce immutable inputs, disposable scratch, restricted children, denied egress and unauthorized host access, exclusion of sensitive mounts and originals, explicit pytest paths and independent observation. Establish these controls before testing without relying on the utility itself.
6. **Verification stages.** Separate baseline verification, development verification, Linux enforcement checks and formal qualification. Synthetic tests supply no proof of real Linux enforcement, serial transport, Mac-side integration or Tart qualification. Preserve the [qualification procedure](plan-139-offline-environment-qualification.md) and [exercise](plan-139-tart-setup-and-qualification.md).

## Scope and stop

Keep [Plan 140](plans/140-plan-139-qualification-utility-design.md) unchanged at SHA-256 `7ab97c79736cdd129a12e94504015437c476855cff47bf97f5afdc3fc92b0fac`. D1–D12 and Global Constraints apply. Keep planning in `codex/136-diagnostics` at `12444b8984b777379d9ba7a5aebea22a10421a76`. The designated future development branch remains `codex/140-qualification-utility` at exactly `bdd831afdafa7d6a61fb6fa816f7699d4e3e1ae1` in the separately designated worktree. Keep `codex/139-integration` reserved separately.

The separate acquisition and baseline proposal remains outside this publication. No operational authority follows. Preserve Option D, Path B, historical and successor pins, frozen experiments and allocations, prior handoffs, private masters and [all remaining boundaries](plan-139-scope-and-worktree-decision.md#remaining-boundaries). B139-2 remains partial, B139-3 unqualified and B139-4 unaccepted.

**Verdict — BLOCKED. Failed — Plan 140 Task 1 lacks checkout creation and verification, verified runtime and isolation, restricted review access, private binding and explicit implementation, fixture and offline test authority.** No acquisition, setup, launches, probes, worktree creation, evidence access, implementation, testing, qualification, reassessment, registration, evaluation, transfer, spending, commits, deployment or cleanup. Stop for owner review.
