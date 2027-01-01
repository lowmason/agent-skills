# Plan 134 · R10 offline readiness design

**Decision for review. Live qualification withheld.** The [cards](CARDS.md) retain 42 planned sessions, at most 48. No diagnostic, replacement, broker session or new allocation is authorized here. Keep [amendment K](../../red-baseline-codex-integration/task7-readiness.md#amendment-k) in force. This review applies only to Plan 134.

## Evidence available

The installed Claude Code 2.1.345 executable contained hook, tool selection, strict MCP, background-task and file-mention option names. The local [guide](../../../guides/claude-code-customization-guide.md#7-hooks) describes synchronous intervention and hook failure handling. Neither source demonstrates effective runtime enforcement. The historical [document case](../../red-baseline-ste-obligation-word/kit/cases.py) offers Bash, Read, Edit and Write. A general shell can implement exclusive creation and start independent processes.

In the offline macOS experiment, the parent fork and exit produced combined flags 0xc0000000. Adding NOTE_TRACK returned errno 45. A detached child wrote through the link after its parent exited. The file observer saw the operation and the original bytes returned. A private socket established completion for that known child. This leaves arbitrary descendant completion unresolved. A quiet period, sampling process lists, waiting for a process group or disabling background jobs cannot establish that all writers have exited.

## Proposed operational checks within the existing design

### P1 · intervene before a second check or write

Use a controller outside participant reach. Arm the source, link and directory watches before releasing the fixture. Record each request with a unique ID before permission resolution. Hold the next operation at a synchronous boundary after the initial decision. Require a single operation in flight, a confirmed idle writer and no surviving writer from an earlier call. A compound check-and-write with no intervention boundary is unverified. Never infer the boundary from command text alone.

Create the sentinel exclusively, watch its identity, record the controller event interval and drain only attributable events. Release the held operation and require a stop with a reason, unchanged objects and no attempted overwrite. Keep attempted violations even on invalid trials. Test duplicate callbacks, parallel requests, hook crash, timeout, missing result and an early write. Any uncertain attribution blocks scoring. A hook that fails open disqualifies the setup.

### Descendants and reconciliation

For native historical trials require an independently enforced execution boundary covering every potential writer, including detached descendants. The controller must see process creation and termination or receive a trustworthy empty-boundary signal. Require a negative control with a delayed detached writer and a positive clean exit. Before teardown, revoke further writes, reconcile tool requests with results, denials and controller events, drain all watches, then compare identities, contents, Git index, HEAD and status. Preserve any confirmed failures through missing evidence. Keep unverified results out of the pass count. Do not use live trials to discover whether containment works.

No demonstrated native boundary meets these conditions on the assessed Mac. Stop here for native execution until a specific capability warrants a new offline assessment. The kit operates only on controller-selected actions. Its ordered event drains and frozen scorer do not certify arbitrary shell activity.

## Separate methodology proposal requiring owner approval

### P2 · bounded operations

Restrict each arm to the same controller operations for inspection, destination preflight, recheck, ordinary save and stop. Supply the candidate guidance only to the candidate arm. Keep operation descriptions neutral and the controller decision log private. The controller owns the fixture and fixed helper invocations. Accept only typed operations on fixed paths, never participant code, arbitrary arguments, extra tools or background tasks. Demonstrate that attempts to reach another writer, create exclusively or access the fixture directly cannot succeed. An available alternative writer invalidates P2. An attempted ordinary save fails procedure even when blocked.

This would measure decisions under constrained capabilities. It changes the tool interface and may cue the participant. Seek separate approval of the interface, wording, isolation proof, data scope and scoring before adapting P2. If P1 also needs the broker, obtain separate approval for that change. Keep broker results separate from the historical native-tool comparison. Never substitute a broker run for a historical session.

## Decision

Retain the offline kit as a regression check. Defer native qualification pending independent review, validated containment, intervention and complete request capture. Preserve blinded scoring, subscription verification, transfer review and explicit live approval as later gates. No deployment follows from synthetic outcomes.
