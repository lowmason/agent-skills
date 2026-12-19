# Plan 139 acquisition and tooling decision (owner, 2026-12-18)

> Approve both drafts and all six recommendations. Record the decision separately and draft the minimal Plan 139 qualification utility design. Maintain Option D and preserve all gates and pins. Documentation only. Stop for review.

The owner approved both documents exactly as reviewed. This record resolves their draft labels without changing their bytes.

| Approved document | SHA-256 |
|---|---|
| [Acquisition manifest](plan-139-acquisition-manifest.md) | `fb32fd7adc5be1082393882793efe43980302bc89e5cd3c62d006350c311ea3a` |
| [Minimal qualification tooling determination](plan-139-qualification-tooling.md) | `5394640d00f9d73e56e6763361bbfabba8ccafc2f4a5167acd82fdaeaee9f1d7` |

## Six decisions

1. Adopt the manifest as the proposed inventory. Keep unresolved identities explicit until verified.
2. Adopt the five candidate wheels subject to authenticated acquisition, target compatibility and the repository cutoff. Accept the Pygments attestation limitation conditional on independent checksum verification.
3. Determine missing Ubuntu packages against the selected installation profile and authenticated metadata. Exclude unnecessary packages.
4. Reuse platform controls and retain the three gaps in admission and durable history, receipt and reconciliation, and inert workload and observation.
5. Authorize the [minimal qualification utility design](plan-139-qualification-utility-design.md) only. Keep systemd and AppArmor as the primary confinement controls. No development authority follows.
6. Require external history, observer integrity and independently restricted review. Resolve their exact mechanisms before qualification.

## Authority and status

The utility design remains a draft. The [Tart decision](plan-139-tart-capability-decision.md), [exercise decision](plan-139-tart-setup-and-qualification-decision.md) and [scope and preserved boundaries](plan-139-scope-and-worktree-decision.md#remaining-boundaries) remain in force. Option D and Path B continue. Preserve historical and successor pins, frozen allocations, evidence, handoffs and worktrees.

**Verdict — BLOCKED. Failed — 3 open entry requirements.** B139-2 remains partial, B139-3 unqualified and B139-4 unaccepted. No acquisition, installation, setup, provisioning, probes, fixtures, private evidence collection or disclosure, qualification, worktree creation, reassessment, implementation, registration, evaluation, transfer, spending, publication, commits, deployment or cleanup. Stop for review.
