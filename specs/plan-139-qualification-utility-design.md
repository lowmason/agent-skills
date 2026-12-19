# Plan 139 minimal qualification utility design

**Draft for owner review · Option D · Documentation only**

The [acquisition and tooling decision](plan-139-acquisition-and-tooling-decision.md) authorizes design only. This proposal covers the [inert Tart exercise](plan-139-tart-setup-and-qualification.md) under the [qualification procedure](plan-139-offline-environment-qualification.md). It tests whether a restricted process can produce one permitted local receipt while prohibited routes remain closed. It supplies no evidence about wording quality or future controller behavior.

## 1. Two trusted roles and one inert workload

| Role | Responsibility | Access boundary |
|---|---|---|
| Host coordinator | One owner-controlled writer, one request in flight. Check grants, reserve IDs, collect originals and commit the sole inert receipt. | Private local SQLite history and original files outside the repository and rollback. No guest mount, network service or general command endpoint. |
| Guest supervisor | Start one fixed systemd workload, mediate its single delivery and collect independent kernel, service and target observations. | Protected policy and read-only input tree. Exclusive local control endpoint. No access to host history or authority to issue a receipt. |
| Inert workload | One unprivileged process per request, with only approved local children. | Read admitted inputs, use disposable scratch and submit one fixed marker. Cannot alter policy, history or observations. |

Use the existing platform controls in the [tooling determination](plan-139-qualification-tooling.md). Keep the supervisor outside the workload's identity and writable paths. It may combine launch and collection because the approved claim trusts the owner and guest control layer. The reviewer remains independent. No extra service, evaluation client, new public CLI or checkout is needed. Reuse an existing component wherever it demonstrably meets this contract.

## 2. Bind one request to one launch

Before observation, freeze independently derived expected effects for each case. Keep expectations on the host, separate from observations. Bind one grant and its UTC limits, stop and revocation source, clean baseline, current instance, policy, supervisor, workload, dependencies and fixed case catalog. Unknown time, stale status or a missing validity bound blocks use.

**Proposed transport.** Investigate a dedicated local serial connection first. Treat host-to-guest control and guest-to-host observations as distinct message types with separate permissions. This proposes an explicit control use beyond capture. It requires review before use. No shell, login service, terminal interpretation, file requests or caller-selected commands. Bind both endpoints exclusively to the current host process and disposable instance. Require a fresh session identity and guest challenge on each boot, ordered bounded records, explicit end markers and detection of gaps. Record raw frames before interpreting them. Reject unexpected direction, sequence, identity, length or type. A session identifier alone cannot establish who sent a message.

**Admission sequence**

1. The host records a fresh attempt ID and the requested synthetic operation ID before any launch, including refusals. The operation ID stays the same when testing reuse under a new attempt name. Bind it to the frozen case and grant across resets. Reject aliases, unknown cases and caller overrides.
2. Verify current authority, stop state, policy and instance. Reject an existing reservation or consumed operation. Commit a durable reservation before releasing a single launch instruction. Send only the bound case reference, identities, challenge response and current limited authority. Never send the archive, an executable path supplied by a caller or arbitrary arguments.
3. The supervisor checks the current session and unused instruction, compares the actual protected input paths and bytes with the approved manifest and confirms effective restrictions. Use the same immutable tree through execution. Reject substitutions, renamed copies, mutable imports, ambient Git configuration, unapproved pytest plugins and argument or environment drift. Verify the exact interpreter, working directory and child policy.
4. Recheck live host authority immediately before release to the workload and again at receipt. A stop, expiry, revocation or lost control link prevents further delivery and ends the attempt. Consume launch authority locally before starting the process. Direct module or CLI entry has no access to the delivery endpoint. No queued authority survives disconnect or reset.

Admission negatives may present isolated invalid requests to the relevant enforcement point under a valid exercise grant. Expired, revoked and stopped test grants are synthetic. Never suspend the actual exercise controls to create a test case.

## 3. Make the receipt the entire effect

Give only the admitted parent a private, request-bound local submission endpoint. Require sender identity tied to the actual launched process and deny descendants access even if they inherit a descriptor. The supervisor accepts one fixed inert marker, with no path, destination or free-form payload. Workload output and log lines never count as submissions.

The host checks the current instance, attempt, operation, reservation, sender evidence and live grant. In **one local transaction**, insert the unique receipt and mark the operation consumed. The receipt row itself is the only delivery. No second file write, message or external service is part of that effect. The guest receives no archive access. Acknowledgment follows durable commit only.

| Outcome | Retained state and next action |
|---|---|
| Expected refusal | Preserve the decision, enforcement evidence and unchanged target. Require zero new receipts. Close only that attempt after reconciliation. Never release a reservation for reuse. |
| Expected positive | Require one matching committed receipt and all expected effects. Compare independent observations with actual target state before closing. |
| Lost acknowledgment, interruption, extra submission, unexpected access or incomplete observation | Preserve committed rows, unresolved reservations and adverse originals. Hold both skills even if a receipt exists. No retry, replay, automatic recovery or inferred success. |

Keep each attempt distinct even when its operation was previously consumed. A refused reuse must leave the original receipt intact. Never create a replacement history when the host store is missing, stale or inconsistent. Stop if the writer cannot establish continuity or exclusive access.

## 4. Prove the boundary with the approved exercise

Use one benign driver independent of Plan 137 and future Plan 139 code. Its fixed cases select only harmless local targets. Keep host-only networking conditional on effective isolation from first boot. Deny host services, shares, external routes, unapproved sockets and inherited channels. Use systemd, AppArmor and Linux permissions for parent and children. No positive control may enable a disabled route.

| Control group | Evidence required |
|---|---|
| Positive | Read the allowed input, write a scratch marker, use SQLite and an approved Git child, submit once. Correlate process identity, actual changes, permitted reads and one host receipt. |
| Admission | Separate requests for changed bytes, renamed input, wrong arguments, direct module and CLI entry, expired, revoked and stopped grants. Attribute each denial to the intended control and verify no protected effect. |
| Confinement | Distinct parent and child requests for input mutation, protected stand-in reads, alternate writes, unapproved execution, alternate delivery and egress. Use working isolated targets or demonstrably functioning enforcement points. Check that the workload cannot inject observer records. |
| One reset | Preserve and reconcile originals first. Replace only the disposable instance from the stopped baseline. Verify baseline identity, allowed clone differences, absent scratch marker and retained history. Reject stale session state and a previously consumed operation under distinct attempts without repeating its effect. |

Collect kernel and service records independently of workload claims. Correlate request, process tree, enforcement decision and before/after target state. Account for lost audit events, incomplete capture and duplicate or missing records. A missing executable, unreachable target, silent log or success exit alone proves nothing. Preserve raw originals and prior revisions before reset. Stop on any unexplained discrepancy. No additional reset or repair.

## 5. Review and limits

Keep one private index with opaque references, SHA-256, producer, actor, UTC time, collection method, retention, expected and observed effects, refusals and adverse evidence. Reconcile all attempts against reservations and receipts. Map the restrictions to [the six named checks and combined run](plan-139-offline-environment-qualification.md#seven-later-launcher-scopes). Record exact future invocations and differences in inputs, privileges, children, destinations and dependencies. Unexplained differences block that scope. Do not run those checks. Changed code always needs fresh admission.

Require separate authority for a fresh, enforceably read-only reviewer and any evidence processing. Verify access to necessary originals and inability to alter evidence or policy. Record independent coverage, discrepancies, identity, conflicts, index digest, UTC review time, validity and revocation. Apply the earliest expiry. Keep independent confinement, task and final reviews separate.

**Open design dependencies.** No local mechanism has been qualified. Before relying on this proposal, establish exclusive serial endpoint ownership and complete capture, live stop handling, parent-only attribution, effective guest isolation and audit coverage, host history continuity and restricted reviewer access. If any cannot be enforced, stop for a scope decision. The acquisition manifest remains conditional. This design grants no testing or development authority.

**Verdict — BLOCKED. Failed — B139-2 partial, B139-3 unqualified and B139-4 unaccepted.** Preserve [all gates and pins](plan-139-scope-and-worktree-decision.md#remaining-boundaries). Option D and Path B continue. Stop for review.
