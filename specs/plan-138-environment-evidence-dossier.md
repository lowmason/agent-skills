# Plan 138 environment evidence dossier specification

> **Publication copy.** Private details omitted. Original document SHA-256 `60cbbab8ff874919d660712d60f5ed4ef315feb9cd186d2ef7e6d90dc21b1b7c`. Use the approved originals for identity checks. This copy grants no execution authority.

**Draft for owner review · 2026-12-18 · Documentation only.** Task 1 remains **BLOCKED** on B1–B6. This specification describes what an owner-supplied dossier must establish for the next separately authorized read-only assessment. It supplies no platform evidence and selects no platform, operator or reviewer.

## 1. Scope and authority

Apply [Plan 138](plans/138-plan-136-r4-r5-integration-design.md) Global Constraints, D1–D12, the supervisor requirements immediately above Task 1 and Task 1 Steps 1–3. Preserve the [integration design](plan-136-r4-r5-integration-design.md#enforcing-one-route), including the R4–R5 controller invocation exception only. Stop on conflict or drift. A change to the plan needs explicit owner review.

Task 1 asks whether an identified environment already enforces the boundaries needed for restricted offline development. Assess existing records only. A proposed configuration explains intent. An observation shows what happened under specified conditions. An independent reviewer must verify the original evidence and its applicability to the exact environment. A proposal, a simulator result or a writable checkout cannot establish confinement.

Require existing platform evidence of allowed and denied access before implementation. Reserve proof about the actual integrated controller, its measured build, all four suites and end-to-end run, pilot, probe and grading paths for the later authorized tasks. Do not demand a future binary, fixture outputs, registration or campaign receipts to pass Task 1. Do require the current launcher’s measurements, admission rules for future builds and exact restricted procedures.

### Approaches and proposed defaults

A single private report is easy to read but can obscure missing controls. A public evidence bundle risks exposing private identities and operational details. This draft proposes a reusable checklist plus a private evidence index. Each conclusion can then be traced to independently held originals. The following conventions are proposals for review.

1. Keep the populated index and evidence outside Git. Bind the exact index bytes by SHA-256 in a separate independent attestation.
2. Track each requirement individually, distinguishing proposed, observed and independently verified support. No partial pass.
3. Use a common record for all nine supervisor interfaces while leaving transport and platform choices to the owner’s dossier.
4. Keep evidence production, custody, witness operation and independent review separately accountable. Document actual control and conflicts.
5. Use the earliest applicable expiry and invalidate on material change. Do not infer a fixed lifetime.
6. Report a single readiness verdict with itemized gaps, including adverse and unavailable evidence. Leave every downstream permission separate.

## 2. Identity and private evidence index

Recheck the approved successor handoff and original brief, [decision](plan-136-r4-r5-digest-decision.md), [amendment](plan-136-r4-r5-digest-reconciliation.md), local plan and Task 1 Step 1 inputs against the approved chain. Retain the reverse check of the Plan 137 review diff. Verify the approved successor handoff digest privately. Preserve the current-text base `12444b8`, historical helper blobs at `4efdc8b` and separately approved successor blobs at `bdd831a`. Resolve only the full identities in the approved records. Neither source revision supplies a future registration commit or independently held campaign index digest.

The private dossier index identifies its revision, predecessor if any, scope, exact platform and configuration inventory, applicable plan and decision digests, evidence custodian and review interval. Use immutable identifiers and exact file digests. Keep the approved index digest and reviewer attestation outside the index and outside guest rollback. Verify provenance against independently trusted records. A matching digest alone establishes only byte identity.

For each requirement below, including each interface and each access route, record the following fields.

| Field | Required contents |
|---|---|
| Claim | Stable item ID, B number, scope, expected behavior, enforcement point and accountable role |
| Original | Private reference, SHA-256, source, producer, collection method, UTC observation time, platform and configuration identity |
| Observation | Actor and privileges, route, preconditions, expected and observed decision, reason, effect or demonstrated absence of effect, correlated independent record |
| Review | Independent reviewer, verification method, evidence references, discrepancies, conclusion, review time, validity start and expiry in UTC, revocation status |
| Disposition | Proposed, observed or independently verified support, plus any missing, conflicting, stale or adverse evidence and its resolution history |

Keep originals, earlier revisions and failures intact. Link corrections to their predecessors. Use opaque references in shared reports. Keep names, private mappings, operational paths, commands and raw records under controlled custody. If redaction prevents independent verification, mark the item blocked. No transfer is implied.

## 3. Evidence inventory and rejection criteria

Each row requires the complete supporting records in §2. A missing subitem blocks its row. The last column gives examples of decisive gaps.

| ID | Required evidence for acceptance | Block when |
|---|---|---|
| B1 · Environment | Exact disposable VM image, version and digest, runtime and host boundary, effective configuration, immutable mount inventory and access modes, distinct OS identities and privileges, writable areas and reset domain. Match observations to this instance or demonstrate exact applicability to its measured configuration. | Only a product name, mutable image tag or intended policy is available, or a writable alias reaches protected inputs. |
| B2 · Confinement | Measured supervisor and launcher, fixed adapter allowlist, executable and dependency admission, effective process and filesystem restrictions including children, default-deny egress and one mediated inert sink. Correlate allowed and denied paths with independent observations. | A child, alternate checkout, writable import, direct process or alternate destination escapes enforcement, or the only proof is an application refusal. |
| B3 · Interfaces | Complete §4 contracts, protected input provenance, documented mismatch behavior and evidence of platform enforcement for every applicable boundary. | Any contract is unspecified, depends on a caller assertion or permits an unmeasured override. |
| B4 · Custody and recovery | Protected stores, access matrix, independent current authority and revocation, durable ordering, append-only witness outside guest rollback, retention and reconciliation across reset. Show who can change, restore or delete each record. | Guest restoration can erase or rewind the witness, a revoked permission survives, or a missing receipt is taken as proof of no delivery. |
| B5 · Procedures | Exact restricted launch and test commands for each planned module and final assessment, measured entry point, working directory, environment, allowed parameters, process identity, mounts, destinations, refusal handling, reset boundaries and records retained. Map each procedure to B1–B4. | A shell shortcut, ambient command, arbitrary endpoint or undocumented reset is needed. A procedure alone cannot prove enforcement. |
| B6 · Assurance | Private role assignments under §5, independent review of every claim and original, signed or otherwise independently authenticated conclusion tied to the exact index, scope, validity and revocation evidence. | A role, independence check, expiry or sign-off is absent, disputed or unverifiable. |

For B2 and B4, require a route inventory showing what each identity can reach. Include ordinary CLI and direct module access, copied or renamed inputs, child processes, alternate paths, protected stores, reader channels, external access and reset or restore. For each permitted platform route, pair an observed allowed operation through the measured path with evidence that prohibited alternatives were denied. Identify the protected resource and verify the effects independently. An unavailable service, unrelated error or silent log cannot demonstrate denial. Keep the design’s threat limits explicit, including privileged administrator and compromised supervisor exclusions.

### Boundaries reserved for the future controller

Under proposed default 2, distinguish a platform permission from a controller-only action. When no caller may use a resource yet, require the current deny policy, evidence of denial and an independent check that the resource and enforcement point were present and functioning. Do not grant an exception to obtain a positive result. Reserve the controller-only positive for later integration checks.

An existing measured workload against inert resources can support a platform claim only if independent review shows the same effective launcher, adapter restrictions, privilege boundary, policy, resource protections, destination restrictions and witness coverage for that claim. Record all differences and their effects. A difference that can affect enforcement or an unverified mapping blocks reliance. Such records cannot establish controller admission, ledger access or delivery for the future build.

## 4. Supervisor interface record for B3

For each row specify the provider and consumer identities, measured process context, protected source, transport, exact record encoding and schema, units, ordering, authentication and freshness checks, success response, refusal response, timeout or uncertainty handling, observable effects and evidence references. Document how one fixed operation per process resolves inputs without caller arguments. Reject overrides, mismatched identities and malformed or stale records. Identify which guarantees the platform already enforces and which controller behavior remains for later tests.

| Interface | What the dossier must bind |
|---|---|
| Immutable input | Exact snapshot identity, mount and allowed reads, verification through use and response to substitution |
| Current authority | Independent issuer, action scope, generation, expiry, revocation and rejection of replay |
| Clock | Trusted time source, units, ordering, permitted uncertainty and refusal on rollback or unavailable time |
| Stop generation | Authoritative stop state and ordering against single-use consumption, including a stop before consumption |
| Sealed content | Access policy, identity of selected bytes, verification without preview and refusal before eligibility |
| Ledger | Exclusive writer, durable reservation and intent records, transaction boundary and detection of restoration or forks |
| Private custody | Protected mappings, assigned reader views, locks, quarantine and who can release or revoke access |
| Single-use consumption | One immutable intent shared with ledger and witness, destination and payload binding, atomic consumption, no retries or redirects, hold on uncertain delivery |
| External witness | Independent operator, append-only sequence outside guest rollback, correlation across creation, intents, deliveries and locks, and discrepancy handling |

For each interface, record two separate conclusions under proposed default 3.

- **Required now.** Verify the complete contract and existing enforcement of its platform prerequisites. These include who can supply or change protected inputs, access stores and channels, revoke authority, control time and stop state, or restore records. Require observed enforcement for any guarantee attributed to an existing service. For instance, if the service claims to serialize stops and consumption, its claim needs independently verified ordering evidence.
- **Required later.** Identify the responsible component and the planned restricted check for each behavior that depends on the future implementation. Examples include the controller’s handling of a stop racing consumption, refusal after witness disagreement and preservation of an uncertain reservation. Record these as unproven integration obligations. A missing platform prerequisite cannot move into this category. An unclear assignment blocks B3.

For example, a restored guest can present an internally consistent ledger while the witness retains a later event. The dossier must explain which independent record reveals the discrepancy and how access stays withheld. An unexplained gap requires a hold with evidence preserved. Never infer permission to retry.

## 5. Ownership, validity and reassessment

| Role | Private accountability and independence check |
|---|---|
| Owner | Supplies the exact platform binding and scope. Reviews the readiness report and any necessary plan changes. Grants subsequent permissions separately. |
| Platform operator | Identifies configuration, measured procedures and reset powers. Discloses administrative access and produces attributable observations. |
| Independent custodian | Controls protected originals, mappings, locks and current authority with the owner outside the caller workspace. Documents who can revoke access. |
| Independent witness operator | Controls witness integrity, retention and continuity beyond guest reset. Demonstrates separation from the guest and delivery caller. |
| Independent reviewer | Checks originals, coverage, conflicting evidence, role separation and validity. Attests to the exact scope and index independently of the work reviewed. |

Record actual people, identities, privileges, delegations, shared administration and conflicts privately. Reject self-review or any overlap that defeats independent custody, witness integrity or review. Titles alone cannot demonstrate separation. Preserve the separate fresh task-reviewer requirement under Plan 138. Writable-session advice cannot supply required independent acceptance. No inherited reviewer fallback.

At assessment time and each later session, verify identity, current authority and revocation status. The common validity window begins at the latest required start and ends at the earliest expiry, including the independent sign-off. Missing bounds, uncertain time, no overlap or a time outside that window means BLOCKED. Recheck after changes to measurements, mounts, privileges, contracts, procedures, trust relationships, reset state or evidence. On drift, incident, revocation or unresolved conflict, withhold reliance immediately. Preserve adverse records and require a current independently reviewed binding before reassessment. No automatic renewal.

## 6. Assessment output and stop rule

Return the read-only assessment in chat. Identify assessment time, exact scope, reviewed inputs and index digest, opaque evidence and reviewer references, validity window, B1–B6 outcomes, uncovered subitems, adverse findings and required resolutions. Explicitly mark absent values as unavailable. Do not create a ledger or modify the dossier during assessment.

**READY** requires matching inputs, complete current independently verified support for every requirement, independent sign-off and required review acceptance. **BLOCKED** applies otherwise. Report all known gaps even when one suffices. No averaging, waived rows or inference from successful source checks. Stop before Task 2 in either case. Owner review of the exact binding and separate implementation permission remain mandatory.

## 7. Preserved boundaries

This draft authorizes no evidence collection, setup, provisioning, authentication, probes, fixture generation, simulation, implementation, registration, transfer, evaluation, grading, patch application, deployment, commit, cleanup or retirement. Zero real calls and $0. Preserve the pinned worktree, primary drafts, original handoffs, shared CLI, frozen runner and Plan 137 reference evidence. Keep later committed identity, non-bypass, fixture-output review and operational grants separate.

Apply the [amendment review boundary](plan-136-r4-r5-digest-reconciliation.md#review-boundary) in full. Preserve Plan 132 K under M, suspended qualification and all frozen allocations. Keep Plan 134 and RD5 isolated at `d12096f`, conditionally deferred with 36 unused positions, unchanged watch and deployment withheld. Preserve Plan 135 Failed alongside Verdict, complete coverage and withheld incomplete comparisons. Keep R3 on protected-baseline hold and all three patches unapplied. R4 and R5 retain separate §9 evidence, exact adoption and rollback gates. Plan 136 Task 5 steps 4–5, final review, retirement and Stage 2 remain open.
