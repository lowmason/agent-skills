# Plan 138 B4/B6 assurance responsibility and independence

**Draft for owner review · 2026-12-18 · Option D remains in force.** No roles assigned. No equivalence finding. Task 1 remains **BLOCKED** on B1–B6.

## 1. Scope and decision rule

The [options decision](plan-138-architecture-options-decision.md) at SHA-256 `2c2175ae4263d91327b175bc60186e6a1bf43f4e952e9d80e75f691db552eb5d` authorizes this draft. Option A supplies the standard. Option B3 denotes the single-maintainer variant with independent assurance functions. The dossier row B3 separately covers nine supervisor interfaces. Option C remains outside scope.

Apply the [integration design](plan-136-r4-r5-integration-design.md#enforcing-one-route), [Plan 138](plans/138-plan-136-r4-r5-integration-design.md) D1–D12 and [approved dossier](plan-138-environment-evidence-dossier.md) under its [six defaults](plan-138-environment-evidence-dossier-decision.md). This draft clarifies how to examine B4 custody and recovery and B6 assurance. It changes no acceptance criterion. Missing, conflicting or stale support blocks reliance. Refer any conflict to the owner before proceeding.

The inventory identifies owner-administered development resources, hosted engineering history and AI review capacity. Independent custody and qualifying review arrangements remain unidentified. Witness guarantees remain unverified. Neither an environment nor a live service has been assessed here.

For each claim, ask who can cause the event, who can alter or suppress its record, what independent source reveals an omission and who can withhold reliance. Trace ordinary access, delegation, shared administration, recovery powers and control of the records used to authenticate the conclusion. A design is a candidate for review only if every dependency has an accountable explanation. Only the approved dossier process can establish readiness.

## 2. Responsibilities and conflicts

| Role | Accountable action | Independence question |
|---|---|---|
| Owner | Defines scope and binding, shares control of current authority, locks and revocation with the custodian, grants later permissions separately | Could an owner decision substitute for missing custody, review or sign-off? Reject that substitution. |
| Platform operator | Describes the host, guest, measurements, identities, restricted procedures and reset powers. Produces attributable observations. | Can the producer choose the only evidence the reviewer sees or authenticate their own work? |
| Independent custodian | Protects originals, mappings, assignments, locks and access outside the caller workspace. Preserves adverse records and controls release within scope. | Can the producer or caller silently replace the originals, expose a private mapping or undo revocation? |
| Independent witness operator | Protects ordered history, retention and continuity beyond guest rollback. Accounts for gaps, forks and restoration. | Can the guest or delivery caller suppress a required event without detection or rewind the independent history? |
| Independent reviewer | Examines originals, coverage, discrepancies, conflicts, control and validity. Authenticates a separate conclusion about the exact index. | Can the subject of review determine the conclusion, impersonate the reviewer or restrict inspection to selected successes? |

Record actual people, identities, privileges, delegations, recovery paths and conflicts privately in any future authorized dossier. Evaluate combinations across all roles, including the powers to replace an operator or change access policy. No fixed headcount or vendor choice follows from these roles.

| Overlap | Proposed treatment under the existing standard |
|---|---|
| Owner and platform operator | Potentially compatible if production is attributable and independent custody, witnessing and review remain effective. |
| Owner or producer also controlling custody or witness administration | Require a specific account of who controls originals, retention, reset and revocation. Reject unilateral control that defeats independent accountability. Separate accounts under the same effective authority do not resolve the conflict. |
| Custodian and witness operator sharing administration | Examine whether one action can erase both sources or conceal a discrepancy. Block if independence is defeated or unresolved. |
| Reviewer examining their own production, custody or witness work | Reject self-review. An independent reviewer must cover every claim, including the controls over the evidence itself. |
| Shared infrastructure or delegated service | Identify the accountable operators, actual access and common recovery powers. A service name provides no independence finding. |

Keep the approved threat limits. The proof excludes a privileged administrator acting adversarially, a compromised supervisor and a dishonest provider. It still requires disclosure of ordinary administrative powers and conflicting assignments. Host ownership alone decides neither acceptance nor rejection.

## 3. Effective privilege matrix

This proposed matrix describes responsibilities to justify in a future private binding. It grants no access. For each row document who can create, read, alter, delete, restore, revoke access or authenticate, including indirect powers. Record explicit denials, enforcement points and corroborating originals under dossier §2. An unknown power remains unresolved. Preserve the original and link a correction as a new record.

| Evidence class | Create and read | Alter, delete or restore | Revoke or authenticate |
|---|---|---|---|
| Platform measurements and route observations | Operator produces. Custodian preserves. Reviewer examines originals and independent observations. | Operator discloses configuration and reset powers. A changed binding invalidates reliance. Preserve prior observations. | Custodian controls access. Reviewer checks provenance and applicability. |
| Authority, stop state and locks | Owner and custodian control protected decisions. Supervisor and service receive only applicable state. | Preserve generations and prior decisions. A restore cannot renew a revoked grant or erase a stop. | Identify independent issuer and revocation powers. Verify generation, ordering, expiry and current status. |
| Intent, reservation and delivery receipts | Controller alone accesses the authoritative ledger. Service records consumption. Review uses protected original evidence through authorized views. | Preserve intent and charges. Detect restored, missing or forked state before reliance. No manual repair to a successful state. | Authority controls future effects. Independent receipts corroborate service and ledger history. |
| Witness sequence | Independent operator protects append and authorized inspection. Guest and caller cannot select the only history. | Document retention, deletion powers and continuity beyond guest restore. No silent truncation or replacement. | Identify who controls access. Verify sequence and source independently of the guest. |
| Original evidence, private mappings and reader locks | Custodian protects originals. Readers receive assigned views only. Reviewer needs appropriate access without breaking blinding. | Preserve earlier versions, disputes and locked originals. Missing mappings block recovery. | Custodian controls release and revocation. Verify locks and assignments against independent history. |
| Private Part A index | Identify preparer and custodian. Reviewer compares exact bytes with held originals and predecessor. | Any correction produces a distinct revision. Preserve prior index and binding. | Custodian protects access. Independent reviewer binds the exact SHA-256 in Part B. |
| Detached Part B attestation | Independent reviewer issues. Authorized assessors verify scope and identity. | Preserve outside index and guest rollback. Changed index requires a current independent binding. | Document signatory authentication and who can revoke. Verify status independently of the producer. |

No matrix entry opens the ledger, sealed content or private channels to a new caller. If restricted views prevent verification of an original, block the claim. Preserve blinding and seek separate reconciliation.

## 4. B4 custody, witnessing and recovery

**Custody.** Account for every original, predecessor, adverse observation, dispute and correction. Compare the expected route inventory with attributable records from the enforcement points. Show how an omitted failure would be discovered even when every submitted digest matches. Maintain protected originals and mappings outside the caller workspace. Keep populated records outside Git.

**Witness.** Establish independent ordered coverage of creation, intents, deliveries and locks beyond guest rollback. Correlate authority, stops, denials, receipts and recovery decisions with the applicable independent records. Identify retention, reset domains, access changes and who can detect gaps. A second copy generated solely from a restored ledger cannot establish continuity.

**Reconciliation.** For future integrated behavior use the same immutable intent across ledger, single-use service and witness. Check original history first on restart. A stop ordered before consumption cancels delivery. Uncertain consumption remains a possible send. Preserve the reservation, withhold further effects and never retry on missing evidence. Require renewed authority for demonstrably unsent work. Never initialize from missing restart state. Reject duplicate creation, forks, copied receipts and unexplained gaps.

On quarantine hold both skills, retain locks and disputes and apply the integration design’s independent clearance rule in full. Shared-control or reader uncertainty keeps both on hold. No backfill, replacement or rescoring.

**Stage boundary.** Task 1 needs complete contracts and independently verified existing platform prerequisites, including any claimed ordering guarantees. For a permitted route pair an observed allowed operation with independently confirmed denial of alternatives and absence of prohibited effects. For a resource currently closed to all callers require observed denial and independent proof that the resource and enforcement point functioned. Reserve controller-only positives and integrated route proof for later authorized tasks. No exception for obtaining evidence.

## 5. B6 independent examination and validity

The reviewer independently determines the required coverage from the approved scope and compares it with the exact private index, protected originals and independently held history. Check each claim, route, interface and procedure, including contrary results, missing records, identity changes and privilege overlaps. Record proposed, observed and independently verified support separately. State discrepancies and unresolved items even when one failure suffices. A correct hash cannot establish completeness.

Part B must independently authenticate the exact Part A index ID, revision, SHA-256, scope, evidence references, reviewer identity, method, findings, conclusion, UTC review time and validity, including how revocation is checked. Keep the binding outside the index and guest rollback. Reconcile the latest required start with the earliest expiry across supporting records and sign-off. No assumed lifetime or automatic renewal. Missing bounds, uncertain time, no overlap, expiry, revocation or unresolved conflict blocks reliance.

Recheck identity, authority and revocation each session. Invalidate reliance on material change to measurements, mounts, privileges, procedures, contracts, trust relationships, reset state or evidence. Preserve prior findings and require a current independently reviewed binding before a separately authorized reassessment. Part C remains a chat-only report. Keep Failed alongside Verdict and itemize all gaps.

AI may assist with authorized analytical review within applicable access and transfer limits. Fresh context or model diversity alone establishes no completeness, independent custody or signatory authority. Any qualifying AI-based arrangement needs separate justification and explicit approval, including accountability, independent original access, conflict handling and authentication. Self-review stays prohibited. Preserve fresh task-reviewer acceptance, independent confinement review and final code-reviewer review separately. Writable advice cannot supply acceptance. No inherited fallback.

## 6. Offline compatibility

External means outside the guest rollback domain for witness continuity. It implies no network permission. A separately controlled offline component is conceivable if the binding demonstrates independent operation, authenticated ordering and survival across restore. Identify how each assurance function could work with default-deny networking, the sole mediated inert destination and no external transfer. If it depends on an online check or a later upload to reconstruct missing history, the proposed offline binding is inadequate.

Existing repository protections, hosted history and CI may corroborate their documented engineering scope. They leave witness coverage, retention, control and independent sign-off unverified. No service inspection or assignment follows. Preserve all nine supervisor contracts and seven restricted procedure scopes, including one fixed operation per process and no ambient caller override.

## 7. Illustrative decisions for future review

These examples describe reasoning only. None is an observation or a pass.

| Hypothetical arrangement | Disposition and decisive reason |
|---|---|
| One maintainer operates the host. Independently accountable controls preserve originals and ordered history across guest restore. An independent reviewer can reconcile every original and authenticate the index. | Plausible candidate for full evidence review under Option A. Confirm actual rights, failure coverage and validity before reliance. |
| Local accounts use different labels but ordinary recovery rights let the producer replace both originals and witness history undetected. | Block B4 and B6. The claimed independent checks share the same failure. |
| Guest history is internally consistent after restore. The witness retains a later consumed intent. | Hold. Preserve both histories and the reservation. Never infer permission to resend. |
| A protected repository records successful jobs while a denied child process has no independently verifiable effect record. | Block the affected route. Hosted success cannot establish denial or completeness. |
| A fresh AI reviewer sees a producer-selected bundle or an independent reviewer signs an earlier index. | Block B6. The first lacks completeness evidence and the second lacks the current binding. |
| A witness is unreachable and the only proposed remedy is a live external query. | Withhold reliance. No network exception or fallback is authorized. |

## 8. Amendment triggers and stop rule

A different product or role allocation may remain within scope if it meets every existing requirement and receives the required binding review. Escalate proposals that replace the disposable VM, weaken independent custody or witnessing, permit self-attestation, omit original inspection, change the trust boundary or transport outside approved scope, require network access or transfer, relax non-bypass, or accept partial evidence. Stop for explicit owner reconciliation and any necessary separate amendment. No implicit waiver or change to the scoped CLI exception.

Option D continues. The next feasibility decision depends on a credible account of who independently preserves originals, who detects missing history after reset and who can authenticate a complete examination. No assignments or evidence are requested by this draft. B4/B6 feasibility remains unresolved. B1–B6 remain blocked. A future READY finding would still stop before Task 2 pending owner review and separate implementation authority.

Preserve [dossier §§5–7](plan-138-environment-evidence-dossier.md), the [declaration decision](plan-138-b1-b6-owner-resource-declaration-decision.md), [historical and successor identities](plan-136-r4-r5-digest-decision.md) and the [amendment review boundary](plan-136-r4-r5-digest-reconciliation.md#review-boundary) in full. Keep Plan 132 K under M suspended with frozen allocations, Plan 134 and RD5 isolated at `d12096f` with conditional deferral, all 36 positions unused, watch unchanged and deployment withheld. Preserve Plan 135 reporting, R3 hold, three unapplied patches and separate R4/R5 §9, adoption and rollback gates. Stage 2 remains open.

No population, collection, reassessment, setup, provisioning, authentication, probes, transfer, fixtures, implementation, registration, evaluation, grading, deployment, commit, cleanup or retirement. Zero real calls and $0. Stop for review.
