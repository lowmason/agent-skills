# Plan 139 offline environment qualification

**Draft for owner review · Option D · Verdict BLOCKED · Failed — B139-3 and B139-4 lack verified evidence.**

Can one disposable Tart guest safely host the six restricted synthetic checks and their combined run? Use the [scope decision](plan-139-scope-and-worktree-decision.md) and [Plan 139](plans/139-plan-138-alternative-3-amendment.md) as the limits. Tart with Ubuntu Server LTS ARM64 is a prospective configuration. No product capability, installed version or working isolation is assumed.

This document grants no action. Each future activity needs applicable authority. Prefer existing evidence when it covers the exact controls below. If evidence is missing, report the gap and stop before collecting anything.

## 1. Bind one environment · B139-3

Keep one private evidence index with the originals outside guest rollback and outside the repository. For each original record its SHA-256, producer, collection method and retention terms. Use opaque references in chat. Use the same index for all seven scopes. Record differences per scope only. Before any authorized qualification exercise, freeze the expected effects and identify who derived them independently of the operator's results.

- Record the owner grant, scope, UTC bounds, revocation and stop checks, host boundary, Tart version, guest image digest, effective configuration and clean reset point. Separate the owner, restricted test process and read-only reviewer by effective access. Record who can restore or change each resource.
- Identify the measured launcher and policy, exact invocation, fixed working directory, environment, preinstalled Python 3.13, pytest, Git, SQLite and dependency identities. Bind a read-only source snapshot by digest. Require fresh admission of changed test or module bytes before each later red or green run. Reject mutable imports, ambient configuration, unapproved plugins and caller overrides.
- Allow private disposable scratch for synthetic Git repositories and SQLite. Expose no host home, credentials, agent sockets, shared writable checkout or network destination. Apply restrictions to descendants. Allow only necessary local children and one mediated inert destination. Keep private originals and mappings inaccessible to the workload except for the exact authorized views.

Record the actual enforcement mechanism and access paths. A VM name, intended settings or an application refusal alone cannot establish containment.

## 2. Verify the boundary · B139-3

Use an approved inert workload under the same effective restrictions. No Plan 139 implementation is needed. For each row retain the expected result, observed effect, identity, time, policy decision and original evidence reference. Correlate observations from outside the workload with actual resource state. Use harmless stand-ins for protected data. Never test against real secrets or external services.

| Boundary | Evidence required |
|---|---|
| Admission | One fixed launcher request runs per process. Changed bytes, renamed copies, wrong arguments, direct module or CLI access and expired, revoked or stopped authority cannot produce the protected effect. |
| Files and children | The process can read admitted inputs and use scratch. A necessary local child works. Parent and child cannot alter inputs, read protected stand-ins, run an unapproved child or reach an alternate writable path. |
| Delivery | A uniquely identified inert action reaches only its designated sink. Show enforcement of denied alternate destinations and outbound access for parent and child without sending external traffic. |
| Reset and custody | After an authorized disposable reset, scratch is clean, the admitted baseline matches and the owner retains the original attempt history outside the guest. A stale record or reused attempt cannot silently authorize another effect. Preserve uncertainty and stop. |

Show that each denied target or enforcement point was present and functioning. Silence, missing tools and unrelated errors are inconclusive. For a disabled route, verify denial without enabling it. Preserve all adverse results. On ambiguous consumption, exposure or conflicting history, hold both skills and retain reservations. No retry, reconstruction or automatic clearance.

### Seven later launcher scopes

Bind each exact restricted invocation before entry review, including its process identity, permitted inputs, destinations, refusal, reset and retained records. The common payload is `python -m pytest -q` from the admitted repository root with only the named paths under `specs/acceptance/139/`. The launcher supplies fixed arguments. No shell expansion or ordinary discovery. These are future payloads, never qualification commands.

| Coverage from the original [integration plan](plans/138-plan-136-r4-r5-integration-design.md) | Plan 139 payload | Later proof |
|---|---|---|
| Snapshot | protocol_checks.py | Committed identities and schedule |
| Selection | selection_checks.py | No early reads or pilot access |
| Ledger | history_checks.py | Limits, reservations and receipts |
| Custody and reporting · grading | grading_checks.py | Masking, votes, disputes and locks |
| Custody and reporting · review | review_checks.py | Coverage and independent skill decisions |
| Controller and end-to-end acceptance | integration_checks.py | Single delivery, stop and interruption using history records |
| Combined | All six named files in Plan 139 task order | Reconcile component and integration results, zero skips and zero real calls |

The controller also relies on the ledger checks for single-use intents. The integration check covers end-to-end acceptance across run, disabled pilot, probe and grading. Keep Plan 137 as reference. Reserve future controller behavior, grading locks, registration verification and full route coverage for Tasks 2–7. Never use a platform result as evidence that those checks passed.

## 3. Obtain independent acceptance · B139-4

Use one fresh, separately restricted technical review of the complete boundary evidence. Verify enforced read-only access before review, including inability to edit the evidence or policy. Give the reviewer only authorized originals and necessary context. No inherited implementation conversation, unauthorized transfer or owner self-acceptance. Record reviewer identity, conflicts, restrictions and access gaps. A writable session can advise only.

The reviewer independently derives required coverage, checks the index against originals and adverse records, compares expected and observed effects, and explains why the measured workload covers each proposed scope. Record the finding against the exact index digest, scope, UTC review time, validity and revocation status. Missing access, independence, evidence or unresolved disagreement blocks acceptance. Retain separate fresh task-reviewer, independent confinement and final code-reviewer gates. No role fallback or same-family second opinion.

## 4. Report and stop

Use the latest applicable start and earliest expiry. Missing bounds, uncertain time, drift, reset outside the verified procedure, changed privileges or revocation invalidate reliance. Recheck before use. No assumed lifetime.

At a separately authorized Task 1 reassessment, report **Verdict** and **Failed** together in chat, with scope, evidence references, validity, reviewer finding, exclusions and unresolved rows. Withhold eligibility on any gap. B139-2 still requires separate checkout creation authority and comparison at the designated base. Even complete evidence permits only owner consideration of the exact binding. Stop before Task 2.

Preserve the [scope decision and remaining boundaries](plan-139-scope-and-worktree-decision.md#remaining-boundaries), [Alternative 3 §5](plan-138-alternative-3-amendment.md#5-adoption-boundary-and-next-decision) and [digest review boundary](plan-136-r4-r5-digest-reconciliation.md#review-boundary) in full. No change to Plan 138, Path B, pins, allocations or operational gates. No worktree creation, setup, inspection, provisioning, probes, evidence collection, fixtures, implementation, registration, evaluation, transfer, spend, commits or cleanup.
