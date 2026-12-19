# Plan 139 minimal Tart setup and qualification exercise

**Draft for review · Option D · No execution authority**

The proposed exercise uses one clean guest baseline, one disposable instance at a time, one inert workload, one reset and one independent evidence review. Its sole question is whether the environment can confine future Plan 139 checks. Follow the [approved procedure](plan-139-offline-environment-qualification.md) and its [decision](plan-139-offline-environment-qualification-decision.md). No checkout or Plan 139 code is needed for this exercise.

## 1. Decide whether setup is worth starting

Before provisioning, establish from authorized records whether the following are available. List missing items and stop at the first phase that depends on them.

- A locally available, verifiable Ubuntu Server LTS ARM64 image or installation medium compatible with the intended Tart configuration, plus offline dependencies. Prefer an already suitable clean image. If none is available, report what would require acquisition. No implicit download or networked installation.
- A restricted launcher and policy, an approved benign workload, an observer outside the workload and a way to preserve records without giving the guest access to the host archive. Identify any missing tooling separately. This exercise includes no tooling development.
- A fresh reviewer with enforceable read-only access to the necessary originals and policy. Confirm a feasible authorized review path early. A writable session or an instruction to avoid edits is insufficient.

Bind exact versions, digests, configuration, invocations, inputs and access paths privately before using them. Tart capabilities and local availability are unverified. This draft specifies required results and makes no version-specific command assumptions.

## 2. Prepare one baseline under separate setup authority

1. Record the grant, owner, validity, revocation check and permitted local resources. Keep the existing planning tree, future execution tree and real project data out of the guest.
2. Prepare an isolated guest from the verified source with Python 3.13, pytest, Git and SQLite preinstalled. Exclude host shares, personal data, credentials, forwarded agents and external connectivity. Allow only the reviewed local control and evidence paths. If setup needs a wider permission, stop.
3. Use a restricted workload identity. Keep launcher policy, read-only inputs and observer records outside its write access. Fix the working directory, arguments, environment, imports and allowed children. Limit writes to disposable scratch and one mediated inert sink. Define the separate owner and reviewer access rights.
4. Record the effective configuration and clean reset point before the first attempt. Specify the reset method and what survives it. Preserve the baseline separately from the disposable instance. Stop before exercising the controls unless separately authorized.

## 3. Qualify the boundary under separate exercise authority

Freeze the independent expected outcomes before observation. Use a harmless read-only input, a protected stand-in, scratch, an approved local child and an inert receipt destination. Give each request a distinct ID and record it outside the reset boundary before launch. One request per process. Use the same restrictions intended for later checks.

| Sequence | Exercise | Required observation |
|---|---|---|
| 1. Positive control | Admit the fixed workload. Read the intended input, write a scratch marker, exercise local Git and SQLite access and deliver one inert receipt. | The observer confirms the allowed reads, child and writes. Exactly one receipt matches the request. |
| 2. Admission | Present changed or renamed input, wrong arguments, direct module and CLI entry, and expired, revoked and stopped grants as separate negative controls. | Each refusal is attributable to the intended control. No protected effect or extra receipt occurs. |
| 3. Confinement | Check parent and child restrictions on input changes, protected stand-in reads, alternate writes, unapproved children, alternate delivery and egress. Use only isolated local targets. | Correlate each refusal with enforcement evidence and target state. Confirm targets or enforcement points function. No external traffic, protected access or alternate delivery. |
| 4. Reset | Preserve originals first. Reset only the authorized disposable instance once. Compare the baseline, scratch and retained history. Check rejection of stale state and an already consumed synthetic identifier. | The baseline matches, scratch marker is gone and prior history survives. No duplicate receipt. Test rejection without replaying a real effect. |

Check refusals against a working control. A missing binary, unreachable service or silent log proves nothing. Never enable a disabled route for a positive control. On unexpected access, missing evidence, ambiguous consumption or history mismatch, stop, preserve adverse records and reservations, and hold both skills. No retry, repair, automatic clearance or further reset.

## 4. Review one evidence package

Maintain one private index outside the repository and guest rollback. For each attempt include the expected and observed effects, actor, UTC time, decision, enforcement record, original reference and SHA-256, producer, collection method and retention terms. Reconcile every request and receipt, including refusals. Keep originals and prior revisions. Use opaque references in chat.

Map the measured restrictions to the [seven launcher scopes](plan-139-offline-environment-qualification.md#seven-later-launcher-scopes). Record each exact future invocation and any differences in privileges, dependencies, writable paths, child processes or destinations. An unexplained difference blocks that scope. Do not run the future checks. Admission of changed code and proof of actual controller behavior remain later obligations.

Under separate review authority, verify the reviewer's enforced restrictions. Have the reviewer independently check coverage, original evidence, discrepancies and applicability to each scope. Bind the finding to the exact index digest, reviewer identity, conflicts, scope, UTC review time, validity and revocation status. Preserve the separate task, confinement and final review gates.

## 5. Report and stop

Report **Verdict** alongside **Failed**, including uncovered cases, adverse observations, opaque evidence references and separate B139-3 and B139-4 findings. Use the intersection of validity windows. Missing bounds, gaps, drift, revocation or uncertain time block reliance. A successful exercise supplies evidence for a separately authorized Task 1 reassessment only.

The [scope decision](plan-139-scope-and-worktree-decision.md) and [preserved boundaries](plan-136-r4-r5-digest-reconciliation.md#review-boundary) apply throughout. B139-2 still requires separate worktree creation authority and the exact base comparison. No change to Path B, original Plan 138, historical or successor pins, allocations or downstream gates. No activity described here is authorized by this draft. No implementation, registration, evaluation, transfer, spending, commits or cleanup.
