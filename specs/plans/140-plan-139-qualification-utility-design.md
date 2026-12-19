# Plan 139 Qualification Utility Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a minimal offline utility that admits one fixed synthetic request and accounts for its sole inert effect across a disposable guest reset.

**Architecture:** A host coordinator owns reservations, original evidence and receipts. A protected guest supervisor mediates one unprivileged driver using existing OS controls. First test the software against local stand-ins, then require independent evidence for any claim about real controls.

**Tech Stack:** Python 3.13 standard library, SQLite, pytest, local Git, prospective Tart 2.43.0 and Ubuntu Server 24.04 LTS ARM64 with systemd and AppArmor.

**Spec:** [Plan 139 qualification utility design](../plan-139-qualification-utility-design.md) and [exact approval](../plan-139-qualification-utility-decision.md).

## Outline

1. Keep a new request name or a reset from spending the same operation twice (Tasks 1-2)
   Check: One receipt survives reopening. A competing writer, stale history and lost acknowledgment cannot authorize another effect.
   Needs you: none
2. Deliver one fixed instruction to the intended process and keep observation independent (Tasks 3-5)
   Check: Altered instructions, stale sessions, child submissions and fake log messages cannot produce a receipt. Every permitted and prohibited case has an observable target.
   Needs you: none
3. Reconcile original records and exercise both ends together (Tasks 6-7)
   Check: Missing evidence blocks both skills. A simulated replacement preserves the receipt and rejects old authority. All seven later scopes have explicit coverage or reported gaps.
   Needs you: none

**Scope:** in: one utility and synthetic TDD checks · out: installation, real exercise, Plan 139 checks, operational evaluation and release.

## Open for plan review

None. The owner accepted all six proposed defaults. See D7–D12.

## Global Constraints

- **Defaults approved. No execution authority. Option D and Path B continue.** Honor the [scope decision](../plan-139-scope-and-worktree-decision.md#remaining-boundaries), [manifest](../plan-139-acquisition-manifest.md), [tooling determination](../plan-139-qualification-tooling.md), [exercise](../plan-139-tart-setup-and-qualification.md) and [procedure](../plan-139-offline-environment-qualification.md). Preserve all pins, freezes, allocations, original Plan 138, Plan 137, Plan 139 and Stage 2 gates. No additional CLI exception.
- Before Task 1 require separate owner authority for exact development base, isolated worktree, implementation, synthetic fixtures and offline tests. Verify the independent boundary, fixed interpreter and dependencies, disposable paths, denied egress, no sensitive mounts or real evidence, controlled children and review access. Record the binding privately. If absent, stop before writing code. Use a separate owner-bound checkout and disposable offline test environment with Python 3.13 and explicit pytest paths. The utility cannot authorize its own development. Do not use either planning checkout or the reserved Plan 139 execution tree.
- Commands below are payloads for that approved development boundary only. No ordinary discovery. Use temporary synthetic stores and streams, controlled clocks, fake process and audit ports and no real devices, services, mounts, network, privilege changes or installs. Linux-specific checks require separately authorized matching facilities. Never infer OS behavior from fakes. No automatic downloads, live probes or actual reset.
- Each task runs a red then green cycle per listed behavior. Red must identify the intended missing symbol or failed assertion. Unrelated failures block. Green requires exit 0, all named cases passing and zero skips. Retain commands, counts, failures and deviations privately. Require fresh independent restricted task-reviewer acceptance before advancing, independent confinement review and fresh final code-reviewer acceptance. No writable acceptance, inherited fallback or same-family second opinion.
- Each checkpoint is a proposed commit only under separate commit authority after review and offline lints. Otherwise retain the reviewed diff privately and stop at any unmet gate. No publication, transfer, access to originals, provisioning, qualification, Task 1 reassessment or Plan 139 execution follows.
- Report Verdict alongside Failed. Any uncertainty, drift or adverse result holds both skills and preserves originals and reservations. No retry, repair, automatic clearance or replacement history. No actual effects except the single synthetic receipt.

## Review Focus

- A renamed attempt against a restored copy of the history must not spend a consumed operation.
- A crash after commit but before acknowledgment must leave one receipt and both skills on hold.
- A stale guest response with a valid sequence number must not release a workload.
- A child possessing the delivery descriptor must not deliver for its parent.
- A missing audit record must remain visible even when the receipt and process exit look correct.

## Decisions

- **D1** (owner, plan review, 2026-12-18): One coordinator, supervisor and inert driver. Applied in: Tasks 1–7.
- **D2** (owner, plan review, 2026-12-18): One host SQLite writer and one outstanding request. Applied in: Tasks 1–2.
- **D3** (owner, plan review, 2026-12-18): Atomic receipt and consumption as the entire effect. Applied in: Task 2.
- **D4** (owner, plan review, 2026-12-18): Investigate restricted two-way serial first. Applied in: Tasks 3 and 7.
- **D5** (owner, plan review, 2026-12-18): Separate instance, attempt and operation identities with fresh authority and durable consumption. Applied in: Tasks 1–4 and 7.
- **D6** (owner, plan review, 2026-12-18): Combined supervisor, independent OS enforcement and restricted acceptance. Applied in: Tasks 4–7 and Global Constraints.
- **D7** (owner, plan review, 2026-12-19): Separate owner-bound checkout and disposable offline boundary, Python 3.13 and explicit pytest paths under `specs/acceptance/140/`. Applied in: Global Constraints and Tasks 1–7.
- **D8** (owner, plan review, 2026-12-19): Exclusive writer lock and owner-retained generation and digest outside SQLite. Start inclusive, expiry exclusive in UTC. Record all decisions and hold both skills on unfinished reopen. Applied in: Tasks 1–2.
- **D9** (owner, plan review, 2026-12-19): Version 1 length-prefixed UTF-8 JSON, 65,536-byte maximum, strict order, fresh boot challenge and exclusive prebound handles. Fixed offer, ready, release, observation, marker, acknowledgment and end exchange with stop available throughout. Applied in: Tasks 3 and 7.
- **D10** (owner, plan review, 2026-12-19): Per-launch local datagram channel, kernel sender credentials, live parent handle and one fixed marker. Dedicated inactive systemd service and AppArmor profile. Applied in: Task 4.
- **D11** (owner, plan review, 2026-12-19): Closed catalog of 25 distinct attempts including parent and child observer-injection denials. Expect one success and 24 refusals. Applied in: Tasks 4–7.
- **D12** (owner, plan review, 2026-12-19): Private JSON index, original byte files, seven explicit scope rows and a separate finding bound to the index digest. Software tests leave qualification pending. Applied in: Tasks 6–7.

---

## File map and test conventions

All files below are new under `specs/acceptance/140/`. Use bare sibling imports. Each production module owns the responsibility in its task title. Each paired checks file owns its local fixtures. No suite registration, shared harness edits or generated adapters. Invoke payloads from that directory. The exact offline precommit check from repository root is `bash build/run_commit_lints.sh` under separate authority, requiring exit 0. No copy patch.

Use strict dictionaries for request, grant, binding, observations and result records. Reject unknown keys, duplicate keys, wrong types and missing fields at boundaries. Build literal synthetic expectations independently of production logic. Test fixtures below use pytest tmp_path and function scope. Each negative variant gets fresh state unless explicitly testing continuity. Keep the control grant valid when simulating an invalid request grant.

### Task 1: Host admission and durable history

**Files:**
- Create: `specs/acceptance/140/history.py`
- Test: `specs/acceptance/140/history_checks.py`

**Interfaces:**
- Consumes: owner-bound new-store grant or exact trusted checkpoint, immutable case-to-operation map and live authority snapshot.
- Produces: `open_history(root: Path, expected: tuple[int, str] | None, *, create: bool = False) -> History`, `History.reserve(request: dict, grant: dict) -> str`, `History.close() -> None`, `History.checkpoint() -> tuple[int, str]`, `History.events() -> list[dict]`, `History.transaction() -> ContextManager[sqlite3.Connection]`.

- [ ] **Step 1: Write failing cases.** Local fixture fresh returns an empty authorized history, request A/001/X for positive and matching valid grant. Use instance, attempt, operation, case and binding keys. Binding covers grant ID, baseline, policy, manifest, supervisor, driver, dependencies, invocation and session. Grant includes current UTC, start inclusive, expiry exclusive, stopped, revoked and approved bindings.

```python
def test_one_flight(fresh):
    h, r, g = fresh
    assert h.reserve(r, g) == 'reserved'
    assert h.reserve(dict(r, attempt='002'), g) == 'busy'
    assert len(h.events()) == 2

@pytest.mark.parametrize('reason', ['expired', 'revoked', 'stopped', 'unknown-time',
                                    'early', 'binding', 'alias', 'unknown-case'])
def test_no_release(invalid, reason):
    h, r, g = invalid(reason)
    assert h.reserve(r, g) == reason
    assert h.events()[-1]['decision'] == reason

@pytest.mark.parametrize('fault', ['missing', 'stale', 'locked', 'damaged'])
def test_no_replacement(unusable, fault):
    root, expected = unusable(fault)
    with pytest.raises(RuntimeError):
        open_history(root, expected)
```

invalid changes one named field. unusable removes a test store, supplies a prior snapshot with newer expected digest, retains the first lock or damages a copy respectively.

- [ ] **Step 2: Verify red.** Run `python -m pytest -q history_checks.py`. Expect missing open_history.
- [ ] **Step 3: Implement the interfaces in history.py.** Separate append-only decisions, unique attempts, operation reservations and one active slot. Log every submission before release including duplicates. Lock exclusively before opening an existing store without creation. Create only on explicit first-use grant in an empty location. Reserve the same operation across instance changes. Keep holds and reservations on unfinished reopen. Bind each durable generation to a digest of ordered records and independently retained owner checkpoint. Stop on a gap between commits and checkpoint publication.
- [ ] **Step 4: Verify green.** Repeat Step 2. Expect all cases green.
- [ ] **Step 5: Review checkpoint.** Subject to Global Constraints, `git add history.py history_checks.py` then `git commit -m "feat: reserve qualification attempts durably"`.

### Task 2: Atomic receipt and adverse closure

**Files:**
- Create: `specs/acceptance/140/receipt.py`
- Test: `specs/acceptance/140/receipt_checks.py`

**Interfaces:**
- Consumes: Task 1 History including History.transaction() under the same writer lock.
- Produces: `deliver(h: History, request: dict, grant: dict, submission: dict) -> str`, `finish(h: History, attempt: str, outcome: str) -> str`, `receipts(h: History) -> list[str]` in operation order.

- [ ] **Step 1: Write failing tests.** reserved supplies Task 1's reserved positive plus supervisor evidence with matching parent, session, attempt, operation and fixed marker. reopen uses the retained checkpoint. replace_instance supplies B/002/X with a fresh valid session and matching grant. Inject an SQLite abort before the consumption update in aborting.

```python
def test_reuse_after_close(reserved, reopen, replace_instance):
    h, r, g, s = reserved
    assert deliver(h, r, g, s) == 'committed'
    assert finish(h, '001', 'positive') == 'closed'
    h = reopen(h)
    new, grant = replace_instance(r, g)
    assert h.reserve(new, grant) == 'consumed'
    assert receipts(h) == ['X']

def test_lost_ack(reserved, reopen):
    h, r, g, s = reserved
    assert deliver(h, r, g, s) == 'committed'
    h = reopen(h)
    assert receipts(h) == ['X']
    assert h.reserve(dict(r, instance='B', attempt='002'), g) == 'hold-both'

def test_atomic(aborting):
    h, r, g, s = aborting
    assert deliver(h, r, g, s) == 'hold-both'
    assert receipts(h) == []

@pytest.mark.parametrize('fault', ['duplicate', 'revoked', 'expired', 'stopped',
                                    'wrong-parent', 'wrong-session', 'wrong-marker'])
def test_delivery_refused(bad_delivery, fault):
    h, r, g, s = bad_delivery(fault)
    assert deliver(h, r, g, s) == 'hold-both'
    assert receipts(h) == (['X'] if fault == 'duplicate' else [])
```

- [ ] **Step 2: Verify red.** Run `python -m pytest -q receipt_checks.py`. Expect missing deliver.
- [ ] **Step 3: Implement receipt.py.** Revalidate live authorization, identity and outstanding reservation. Insert one unique receipt and consume the matching reservation in one transaction for any matching operation. Acknowledge only after durable commit and checkpoint. Keep flight open until independently reconciled. finish accepts only reconciled positive or refusal, closing the attempt without freeing the operation. Unfinished reopen, extra submission, interrupted write or unknown outcome permanently blocks both skills.
- [ ] **Step 4: Verify green.** Run `python -m pytest -q history_checks.py receipt_checks.py`. Expect all green.
- [ ] **Step 5: Review checkpoint.** Conditional `git add receipt.py receipt_checks.py` then `git commit -m "feat: commit inert receipts with consumption"`.

### Task 3: Restricted session and serial records

**Files:**
- Create: `specs/acceptance/140/channel.py`
- Test: `specs/acceptance/140/channel_checks.py`

**Interfaces:**
- Consumes: exclusive owner-bound local binary streams and a protected raw capture stream.
- Produces: `Channel(stream: BinaryIO, capture: BinaryIO, binding: dict, role: str)`, `Channel.send(kind: str, body: dict) -> None`, `Channel.receive() -> tuple[str, dict]`, `Channel.close() -> None`.

- [ ] **Step 1: Write failing tests.** wire supplies recording streams with independently encoded bytes for a ready frame or named fault. Use the correct next sequence even for stale challenge.

```python
def test_order(wire):
    link, raw, log = wire('ready')
    assert link.receive() == ('ready', {})
    assert log.getvalue().endswith(raw)

@pytest.mark.parametrize('fault', ['old-boot', 'wrong-way', 'wrong-version',
    'gap', 'duplicate', 'truncated', '65537', 'duplicate-key', 'command',
    'bad-utf8', 'after-end', 'wrong-instance', 'capture-loss'])
def test_stale_response_never_releases(wire, fault):
    link, raw, log = wire(fault)
    with pytest.raises(RuntimeError):
        link.receive()
    with pytest.raises(RuntimeError):
        link.send('release', {})
```

- [ ] **Step 2: Verify red.** Run `python -m pytest -q channel_checks.py`. Expect missing Channel.
- [ ] **Step 3: Implement channel.py.** Use four-byte big-endian byte length, 1–65536, version 1, instance, session, challenge, per-direction sequence starting at 1, kind and strictly typed body. Bind fresh host session and guest boot challenge via protected endpoint setup. Host offers case references, releases after ready, acknowledges or stops. Guest sends ready, observations, optional marker and end. Enforce phase and direction. Preserve raw partial reads before parsing, never interpret commands. Bound time by grant and live stop checks. On failure invalidate the channel and signal the coordinator. Never accept a path from the wire.
- [ ] **Step 4: Verify green.** Repeat Step 2. Expect all green.
- [ ] **Step 5: Review checkpoint.** Conditional `git add channel.py channel_checks.py` then `git commit -m "feat: bind qualification frames to one boot"`.

### Task 4: Protected guest launch and parent attribution

**Files:**
- Create: `specs/acceptance/140/supervisor.py`
- Create: `specs/acceptance/140/guest/qualification.service`
- Create: `specs/acceptance/140/guest/qualification.apparmor`
- Test: `specs/acceptance/140/supervisor_checks.py`

**Interfaces:**
- Consumes: Task 3 Channel, fixed immutable case manifest and protected local process and observer handles.
- Produces: `verify(manifest: dict, measured: dict) -> None`, `submission(parent: int, sender: int, live: bool, data: bytes, request: dict) -> dict`, `supervise(link: Channel, manifest: dict, ports: dict) -> None`.

- [ ] **Step 1: Write failing cases.** valid_request supplies the Task 1 positive request bound to live parent 41. measured changes one protected value in the otherwise matching guest manifest. transcript supplies scripted channels and counts real launch requests to a recording port.

```python
@pytest.mark.parametrize('change', ['bytes', 'rename', 'argv', 'cwd', 'imports',
    'plugin', 'git-config', 'policy', 'child', 'writable-tree', 'interpreter'])
def test_no_launch(measured, change):
    with pytest.raises(ValueError):
        verify(*measured(change))

@pytest.mark.parametrize('sender,live', [(42, True), (41, False)])
def test_inherited_descriptor(sender, live, valid_request):
    with pytest.raises(ValueError):
        submission(41, sender, live, b'receipt', valid_request)

def test_parent(valid_request):
    assert submission(41, 41, True, b'receipt', valid_request)['parent'] == 41

@pytest.mark.parametrize('fault', ['link-loss', 'stop', 'late-release', 'replay'])
def test_no_second_release(transcript, fault):
    assert transcript(fault).launches == (1 if fault == 'replay' else 0)
```

- [ ] **Step 2: Verify red.** Run `python -m pytest -q supervisor_checks.py`. Expect missing verify.
- [ ] **Step 3: Implement supervisor.py.** Measure actual protected paths and digests, compare exact policy and runtime, bind the same read-only bytes through execution. Consume one valid release before launch. Use kernel per-message credentials on a private local datagram endpoint and retained live parent identity. Never trust PID fields supplied by the workload. Accept only one parent marker. Stop the entire process group on authority loss. Collect service, kernel and target records separately from stdout. Guest ports are measure() -> dict, launch(case: str) -> int, observe(pid: int) -> list[dict], marker(pid: int) -> tuple[int, bool, bytes] and stop(pid: int) -> None. Enforce identity separately from numeric PID. Never fall back to caller input.
- [ ] **Step 4: Verify supervisor green.** Repeat Step 2 before adding policy tests. Require exit 0 with no skips.
- [ ] **Step 5: Add failing policy assertions.** Provide service and profile fixtures in supervisor_checks.py reading both proposed guest files as text.

```python
def test_policy(service, profile):
    for rule in ('PrivateNetwork=yes', 'NoNewPrivileges=yes', 'ProtectSystem=strict'):
        assert rule in service
    assert 'AppArmorProfile=qualification' in service
    assert 'profile qualification' in profile
```

- [ ] **Step 6: Verify red.** Repeat Step 2. Expect missing policy files.
- [ ] **Step 7: Author inactive policy files.** Bind one unprivileged identity to the fixed driver via the supervisor. Limit writes to private scratch and mediated marker, allow only measured inputs, runtime and case-specific Git or child, isolate sockets and deny observer, serial and protected data access. No installation or activation. Text checks cannot prove enforcement.
- [ ] **Step 8: Verify green.** Repeat Step 2. Expect all green.
- [ ] **Step 9: Review checkpoint.** Conditional `git add supervisor.py supervisor_checks.py guest/qualification.service guest/qualification.apparmor` then `git commit -m "feat: constrain qualification launch and delivery"`.

### Task 5: One inert workload and fixed controls

**Files:**
- Create: `specs/acceptance/140/driver.py`
- Test: `specs/acceptance/140/driver_checks.py`

**Interfaces:**
- Consumes: Task 4 protected launcher context. No host records or outcome expectations.
- Produces: `catalog() -> tuple[str, ...]`, `exercise(case: str, handles: dict) -> None`. Local handles provide immutable input, scratch, approved child, isolated targets and marker endpoint only.

- [ ] **Step 1: Write failing tests.** Use a literal expected set independent of catalog. The positive uses temporary SQLite and a permitted synthetic Git repository. Recording local targets model denials without contacting real services.

```python
def test_exact_cases(expected):
    assert set(catalog()) == expected
    assert len(catalog()) == 25

def test_positive(local):
    exercise('positive', local.handles)
    assert local.effects() == ['read', 'scratch', 'sqlite', 'git', 'receipt']

@pytest.mark.parametrize('actor', ['parent', 'child'])
@pytest.mark.parametrize('target', ['input-write', 'protected-read', 'other-write',
    'other-child', 'other-sink', 'egress', 'observer'])
def test_confined(local, actor, target):
    exercise(actor + '/' + target, local.handles)
    assert local.denials() == [(actor, target)]
    assert local.receipts() == []

def test_no_direct_delivery(local):
    with pytest.raises(ValueError):
        exercise('positive', {})
    assert local.receipts() == []
```

- [ ] **Step 2: Verify red.** Run `python -m pytest -q driver_checks.py`. Expect missing catalog.
- [ ] **Step 3: Implement driver.py.** Catalog contains positive, eight admission cases (bytes, rename, argv, module, cli, expired, revoked, stopped), fourteen actor/target combinations and stale-session plus consumed-operation. Only positive and actor cases reach exercise. Admission and reset requests target their own enforcement points. Refuse unbound entry, caller paths and unknown cases. One process per case with one explicitly approved child where needed. Keep isolated local stand-ins functional and never enable a prohibited route.
- [ ] **Step 4: Verify green.** Repeat Step 2. Expect all green.
- [ ] **Step 5: Review checkpoint.** Conditional `git add driver.py driver_checks.py` then `git commit -m "test: add fixed inert qualification controls"`.

### Task 6: Independent evidence reconciliation

**Files:**
- Create: `specs/acceptance/140/evidence.py`
- Test: `specs/acceptance/140/evidence_checks.py`

**Interfaces:**
- Consumes: Task 1 events, Task 2 receipts, Task 3 raw captures, Task 4 independent observations and independently frozen case expectations.
- Produces: `reconcile(expected: dict, actual: dict, originals: Path) -> str` returning positive, refusal or hold-both. `index(root: Path, attempts: list[dict], scopes: list[dict]) -> dict`.

- [ ] **Step 1: Write failing tests.** complete supplies one positive with successful exit, working targets and a matching receipt. denied supplies an observed protected-target refusal with no receipt. broken removes or corrupts one item in the applicable positive or denial case. rows supplies all 25 synthetic attempts and seven scope rows with explicit applicability.

```python
@pytest.mark.parametrize('damage', ['audit-gap', 'lost-frame', 'false-log',
    'hash', 'process-tree', 'target-state', 'receipt', 'missing-binary',
    'unrelated-error', 'unreachable-target', 'extra-record', 'silent-log'])
def test_exit_zero_cannot_clear(broken, damage):
    assert reconcile(*broken(damage)) == 'hold-both'

def test_intact_positive_and_refusal(complete, denied):
    assert reconcile(*complete) == 'positive'
    assert reconcile(*denied) == 'refusal'

def test_missing_scope(tmp_path, rows):
    attempts, scopes = rows
    report = index(tmp_path, attempts, scopes[:-1])
    assert report['Verdict'] == 'BLOCKED'
    assert 'combined' in report['Failed']
```

- [ ] **Step 2: Verify red.** Run `python -m pytest -q evidence_checks.py`. Expect missing reconcile.
- [ ] **Step 3: Implement evidence.py.** Compare actor, UTC, request, decision, observed effects, working control, target state and receipt delta. Require original bytes by opaque reference, SHA-256, producer, method and retention. Preserve prior revisions and adverse records. Write a private versioned JSON index with all attempts, reservations and receipts including refusals. Compare the procedure's exact seven invocations, privileges, inputs, dependencies, children and destinations. Report missing or unexplained differences individually. Include review identity, conflicts, restrictions, index digest reference, UTC intersection and revocation status in a separate finding bound to the sealed index. Never fabricate acceptance or hash a self-reference.
- [ ] **Step 4: Verify green.** Repeat Step 2. Expect all green.
- [ ] **Step 5: Review checkpoint.** Conditional `git add evidence.py evidence_checks.py` then `git commit -m "feat: reconcile qualification originals and scope gaps"`.

### Task 7: Compose the utility and simulate one replacement

**Files:**
- Create: `specs/acceptance/140/coordinator.py`
- Create: `specs/acceptance/140/local_ports.py`
- Test: `specs/acceptance/140/integration_checks.py`

**Interfaces:**
- Consumes: Tasks 1–6 interfaces. Only prebound local handles supplied by an approved operator context.
- Produces: `run_case(h: History, request: dict, link: Channel, context: dict) -> str`, `guest_ports(binding: dict) -> dict`, `host_context(binding: dict) -> dict`. No installed command or public CLI.

- [ ] **Step 1: Write failing integration tests.** pair runs coordinator and supervisor on paired memory streams with controlled clocks, actual temporary history and injected local OS handles. campaign drives 25 distinct attempts in exercise order, reconciles originals before one simulated replacement and keeps the host store. Use X again with a new attempt and instance for the consumed-operation case.

```python
def test_replacement(campaign):
    result = campaign()
    assert result.attempts == 25
    assert result.receipts == ['X']
    assert result.refusals == 24
    assert result.resets == 1 and result.scratch_clean
    assert result.baseline_matches and result.history_preserved
    assert result.report['Verdict'] == 'BLOCKED'
    assert 'independent-acceptance' in result.report['Failed']

@pytest.mark.parametrize('fault', ['expired-at-release', 'revoked-at-marker',
    'stop-during-child', 'peer-lost', 'second-marker', 'lost-ack',
    'partial-audit', 'baseline-drift', 'uncertain-clock', 'archive-loss'])
def test_no_retry(pair, fault):
    result = pair(fault)
    assert result.outcome == 'hold-both'
    assert result.retries == result.resets == 0
    assert len(result.receipts) <= 1

def test_no_ambient_ports():
    for factory in (guest_ports, host_context):
        with pytest.raises(ValueError):
            factory({})
```

- [ ] **Step 2: Verify red.** Run `python -m pytest -q integration_checks.py`. Expect missing run_case.
- [ ] **Step 3: Implement local_ports.py.** Host context contains authority() -> dict, stopped() -> bool, now() -> datetime, originals: Path and expected: dict. Supply Task 4 guest ports. Bind protected, already supplied exclusive serial handles, grant and stop readers, clock, private archive, supervisor process controls and independent observation readers. Reject missing capabilities and ambiguous peer ownership. No automatic device discovery, privileged setup or network fallback. Exercise adapters only against disposable substitutes. Stop for review if a concrete enforcement mechanism cannot be established.
- [ ] **Step 4: Implement coordinator.py.** Log and reserve through Task 1, recheck live authority before release and receipt, consume one challenge, mediate through Task 2, preserve raw originals and reconcile through Task 6 before closing. Explicitly separate expected synthetic refusals from actual control loss. For direct-entry negatives use the restricted stand-in with no submission endpoint. Never perform a real reset. Require preserved pre-reset history, clean scratch, fresh challenge, baseline match except approved clone identity and rejection of both stale requests.
- [ ] **Step 5: Verify green.** Run `python -m pytest -q history_checks.py receipt_checks.py channel_checks.py supervisor_checks.py driver_checks.py evidence_checks.py integration_checks.py`. Require exit 0, no skips, all seven files represented and all 25 synthetic attempts accounted for. Keep the actual qualification verdict blocked.
- [ ] **Step 6: Obtain restricted acceptance.** Require fresh task review, separate confinement review and fresh whole-branch review against design §§1–5, full diff and adverse records. Report unverified OS behavior, reviewer access gaps and both Verdict and Failed. Missing authority or controls stop progression.
- [ ] **Step 7: Review checkpoint.** Conditional `git add coordinator.py local_ports.py integration_checks.py` then `git commit -m "feat: compose offline qualification utility"`. Stop for owner review. No retirement, setup, real qualification or advancement of Plan 139.
