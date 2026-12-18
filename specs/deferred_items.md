# Deferred items

## install-py-rework (no plan; branch claude/admiring-ishizaka-3edb6d) — 2026-09-28
- [ ] Bare-name skill handoffs are not install dependencies. `install.py`'s
      `DEPENDENCIES` and the drift scan (`referenced_dependencies()` in
      `build/test_runtime_support.py`) cover another skill's files, named sections,
      and `/commands` only; a `REQUIRED SUB-SKILL: Use <skill>` handoff is not one
      (stated in CLAUDE.md "Editing skills" and the comment above `DEPENDENCIES`).
      So `install.py claude --skill executing-plans` installs a skill whose Step 5
      hands off to finishing-a-development-branch without installing it
      (`skills/executing-plans/SKILL.md:85`; also its "Required workflow skills" list,
      `skills/subagent-driven-development/SKILL.md:477`, and
      `skills/writing-plans/SKILL.md:65,187,191`). Deferred by the owner at the
      finishing review (code-reviewer finding I1 on aa5fe74): counting handoffs would
      pull most of the superpowers set into every closure, and writing-plans hands off
      to subagent-driven-development OR executing-plans, an either/or the table cannot
      express. Size: design. Revisit if: a `--skill` install is reported broken for a
      missing handed-off skill, or the installer gains a way to express alternatives
      or a softer "recommends" tier.

## readonly-guard-leading-token-bypasses (no plan; branch claude/objective-nash-accd9c) — 2026-09-28
- [x] Allowlisted git verbs can run a program through configuration or the environment
      (review section C, out of range). `git -c core.fsmonitor=<cmd> status`, `git -c
      diff.external=<cmd> diff` and `GIT_EXTERNAL_DIFF=<cmd> git diff` run `<cmd>` from
      verbs the allowlist passes: `_locate_git_verb` skips every `-c` value, and
      assignments before a command are never read. Documented under "Not caught" in
      `hooks/README.md`. Deferred by the owner when the review was handed back: out of
      scope for the regression fix. Size: design — deny the program-naming keys (an
      open-ended set: `core.fsmonitor`, `diff.external`, `core.sshCommand`, filter and
      textconv drivers, …) or allow `-c` only for listed keys, which must keep `git -c
      core.pager=cat log`; `GIT_*` assignments pose the same choice. Revisit if: an
      agent is seen setting such a key, or the guard is asked to stop arbitrary
      programs rather than drift off the read-only contract.
      → planned 2026-11-28: specs/plans/121-readonly-guard-glued-qualifier-and-git-config.md
      → done 2026-11-28 (plan 121): `_classify_config` checks `-c` and `--config-env` keys against `GIT_CONFIG_KEYS` and `GIT_CONFIG_PROGRAM_VALUES`, `--exec-path=<dir>` denies, assignments before git meet `GIT_ENV_NAMES` and `GIT_ENV_PROGRAM_VALUES`, and lasting assignments of the names git reads are checked (`hooks/readonly-agent-guard.py`).
- [x] Each of the eight readings holds for a whole line, so a line that needs the flat
      reading for one construct and the nested reading for another is misread by all of
      them (the round-2 review of 854947c: its R1-R4 and Codex P2a/P2b). This is the
      class the branch narrowed but did not close. The round-3 fix (0c1f5c3), answering
      that review, fixed the argument-dropping regressions against main (named-fd locale,
      process substitutions, unquoted `$(…)` and numeric globs in git/sed value slots),
      and the round-4 fix closed the operator lexing the round-3 gate found (`git ><1-1>
      stash`, `git branch >! --format x`, `true&!rm x`). The remaining gaps are also
      present on main, and all are documented under "Not caught" in `hooks/README.md`.
      Each example is allowed because the guard cannot reach the mutator: a reserved word
      or brace group before a git verb (`{ git branch ]] HEAD; }`, `true && { git branch
      ]] HEAD; }`); `=cmd` expansion (`=rm x`); clustered short options ending in a
      value-taker (`exec -la foo rm x`, `env -iu HOME rm x`); zsh's assignment/operand
      grammar (`arr[1]=x rm t`, `ä=x rm t`, `env a-b=x rm t`, `env -- a-b=x rm t`); and a
      glob qualifier glued to the command word (`git(.) stash`, live only with
      `BARE_GLOB_QUAL`, which the Bash tool turns off). Deferred by the owner under the
      no-worse-than-main merge bar: every example is also allowed on main (db5d222).
      Size: design.
      The reviewer's fix sketches, to weigh as one design rather than pile on as ad-hoc
      invariants: use the `spaced` flag so a paren touching `$`/`<`/`>`/`=` always nests
      and only a bare paren takes both readings; add `{` to `LEADING_KEYWORDS` and skip a
      leading `[[ … ]]` in the command-word scan; keep the command word when a group is
      glued to it, so the command is still classified if zsh globs it; strip one leading
      `=` in `_command_name`, quoted or not; parse prefix-utility options getopt-style (this
      subsumes the long-option item above); handle assignments fail-safe by classifying a
      command-position word containing `=` together with the word after it, so an
      ambiguous prefix denies rather than guesses; and for `env`, skip any operand
      containing `=`, including after `--`. Done when: the examples above are denied while
      `git log --format='%(refname)'`, `*(.)`, `(#i)readme*` and the read-only fd and
      process-substitution forms still pass. Revisit if: a hunter finds a mixed-reading
      line that mutates, or the guard is promoted from guardrail toward sandbox.
      → planned 2026-11-11: specs/plans/90-readonly-guard-command-starts.md
      → done 2026-11-12 (plan 90): the guard now reads a word that may lead the command both ways, as a prefix and as the command, and a denial either way stands (c97eb24; the work bound and the 64-candidate cap, a672942 and 1607648; the one-step `=` strip, a9773f2). That closes the 8 recorded lines, by class: a leading brace group 2, a leading `[[ … ]]` test 1, a leading `=` 1, and a word that contains `=` 4. Seven come from this item and one from the README's mixed-reading bullet. `d67f856` closed the 2 clustered-option examples earlier (the item above). The read-only forms this item lists still pass (existing tests, unedited). The transcript sweep found 0 false positives in 150,024 unique commands, and the owner accepted the walk's false-positive class (D2) and the cap's (D5). The glued glob qualifier stays under "Not caught" in `hooks/README.md`, out of scope by the spec's approval (`specs/completed/readonly-guard-command-starts.md`, Non-goals) → item: 90-readonly-guard-command-starts — 2026-11-12

## 34-calibration-check-verdicts — 2026-10-03
- [ ] Shrink the SBC paragraph's version-pinned detail once upstream settles: the "What that
      call actually draws" paragraph in `skills/bayesian-workflow/references/model-criticism.md`
      keeps its version-pinned detail until the pot_c/envelope situation settles upstream.
      When it does, keep the one durable instruction (read the p-value and the highlighted
      points, not a picture of a band) and shrink the version notes to a clause. Evidence on
      arviz-plots 1.3.2 (2026-10-03): the envelope branch of `plot_ecdf_pit` still raises
      `TypeError: 'DataArray' object cannot be interpreted as an integer` (measured on PPC and
      LOO trees, not on the SBC call itself), and `pot_c` false-alarms on grid-valued PPC PITs
      after the coverage fold. Carried from the 20-bayesian-workflow-book-integration item that
      plan 34 half-closed.
      Size: quick-fix. Revisit if: an arviz-plots release fixes or removes `method="envelope"`.
- [ ] Skewed-predictive residual: a skewed predictive with the right mean and variance is not
      labelled `shape mismatch`. This is the first known limit in `assess_pit`'s docstring
      (`skills/bayesian-workflow/scripts/calibration_check.py`). Measured by plan 34's
      acceptance sweep (PPC, seeds 0-99, a standardized Gamma(2) predictive for N(0, 1) data,
      `CALIBRATION_SWEEP=1` in `scripts/test_calibration_check.py`):
      `over-confident (predictions too certain)` 84, `biased (predictions too low) and
      over-confident (predictions too certain)` 12, `under-confident (predictions too
      uncertain)` 2, `biased (predictions too low) and under-confident (predictions too
      uncertain)` 2; `shape mismatch` 0. No rule scored in the 2026-10-03 design pass labelled
      it `shape mismatch`.
      Size: design. Revisit if: a real model's shape failure is reported as a shift or a
      spread error.
- [ ] The saved calibration figures crop their x-label. `save_pit_plot` in
      `skills/bayesian-workflow/scripts/calibration_check.py` calls `pc.savefig(output_path)`,
      and arviz-plots' default layout puts the `PIT` / `ETI %` label below the figure's bottom
      edge, exactly as on `plot_ppc_pit` figures (plan 34, F7; parity kept at the owner's call,
      Q3). `pc.savefig(output_path, bbox_inches="tight")` fixes it on arviz-plots 1.1.0 and
      1.3.2 (checked 2026-10-03).
      Size: quick-fix. Revisit if: arviz-plots changes its default figure layout, or the owner
      wants the saved figures to depart from `plot_ppc_pit` parity.

## 35-claude-code-guide-conformance — 2026-10-04
- [ ] Add the `listing-aggregate` conformance check (plan 35 audit §6, d5, seat check S#5):
      the summed name and description characters against window × fraction. Today 21,297
      characters across 35 skills. It needs the unit the guide leaves open (guide note
      S-109). Size: quick-fix. Blocked until guide note S-109 settles the listing budget's
      unit. Done when: the check is in `CHECKS` in `build/check_conformance.py`, with a
      `[[check]]` entry in `build/cc_guide/conformance.toml` and red-first tests.
      → held 2026-11-11: guide note S-109 is still unsettled. `skills.listing-budget` gives the budget as "roughly 1% of the model's context window (a character budget)", with no unit for the window.
- [ ] Add the `agent-effort-level` conformance check (plan 35 audit §6, d17, seat check
      A#8): blocked until the guide lists the effort levels. Two agents use `xhigh`. Size:
      quick-fix. Blocked until the guide lists the valid effort levels. Done when: the check
      is in `CHECKS` in `build/check_conformance.py`, with a `[[check]]` entry in
      `build/cc_guide/conformance.toml` and red-first tests.
      → held 2026-11-11: the guide still does not list the valid effort levels. Its agent `effort` row gives only `low` … `max` and says that the levels vary by model, so no check can judge `xhigh`.
- [ ] Codex and Gemini guide conformance (conformance spec, Out of scope): the register and
      lint cover the Claude Code guide only, and the register is per guide. Size: design.
      Revisit if: the owner wants the Codex or Gemini guide anchored and checked the same
      way.
- [x] Deviation comments at artifact sites (conformance spec Decision 9): deviations are
      recorded only in `build/cc_guide/conformance.toml`, not beside the artifacts they
      cover. Size: design. Revisit if: drift's R4.5 load check shows a SKILL.md frontmatter
      comment loads in all three runtimes.
      → triggered 2026-11-11: the R4.5 load check ran on 2026-10-12 and passed in all three runtimes (`specs/plans/completed/43-claude-code-drift-automation.md`, "R4.5 load check").
      → retired 2026-11-17: the owner keeps deviations register-only (/deferred owner ruling). `conformance.toml` already lists each exception's artifacts, and a copy at each artifact would need a sync check of its own.
- [x] A distilled `references/` file for writing-skills (conformance spec Decision 10).
      Size: plan. Revisit if: writing-skills is split below 500 body lines (a portability
      Out-of-scope item; R1.7's body-length warning).
      → progress 2026-10-29 (plan 72): the trigger fired. Plan 72 split writing-skills to 434
      body lines and added `references/{discovery,flowcharts,bulletproofing}.md`. This item is
      still open: it asks for a distilled file of Claude Code text, which plan 72 did not write.
      → triggered 2026-10-31: plan 72 split writing-skills to 434 body lines, under 500 (its own 2026-10-29 note).
      → planned 2026-11-12: specs/plans/92-writing-skills-guide-rewrite.md
      → done 2026-11-12 (plan 92): `skills/writing-skills/references/claude-code.md` holds the skill's Claude
      Code facts, and `SKILL.md` and `references/discovery.md` point to it.

## 37-recommend-causal-design (merge review) — 2026-10-04
- [x] Re-run the skill's evaluation on a held-out scenario (code-reviewer, merge review).
      The worked example is the evaluation's focal scenario, and the guided outputs track
      its edge list and exclusion wording; the three application cases ran inside one
      agent, with no control arm. The example was also rewritten at the merge, after the
      evaluation ran (the contract tables, the D -> R edge, a placebo row), so no
      evaluation covers the shipped text. Size: plan. Done when: a scenario the worked
      example does not cover runs in fresh contexts with no-guidance controls against the
      shipped skill, and the record says whether uptake of the causal graph and the status
      contract generalizes.
      → planned 2026-11-12: specs/plans/91-causal-design-heldout-eval.md
      → done 2026-11-12 (plan 91): does not generalize under the owner's strict readings of the contested rules (plan D8). `trial` misses its G and L bars, and `tax` misses G, S and L. All 10 treatment replies gave the correct status label (`plausibly identified`, `conditional`) and drew a graph, against 0 of 10 controls. Record: specs/baseline/red-baseline-causal-design-heldout.md. The C3 follow-up → item: 91-causal-design-heldout-eval — 2026-11-12

## 38-claude-code-drift-automation — 2026-10-05
- [x] Sections created after `baseline init` (plan 38, T7-m3). No R7 subcommand adds a
      guide section created after init, so a new section needs `init --force`, which
      rebuilds every hash. `baseline.derive_changed` (`build/cc_guide/baseline.py`)
      aligns the July, refresh and current guides by heading text, so a later heading
      edit breaks it, and `init --force` with it; and the real-history test in
      `test_baseline.py` reads the working-tree guide (without `encoding='utf-8'`). A
      fix needs a history reference that survives integration: a pinned branch SHA does
      not survive a squash merge. Size: design. Done when: drift spec R7 says how a
      section created after init enters `baseline.json`, and the history test no longer
      depends on the working-tree guide's headings.
      → planned 2026-11-15: specs/plans/99-cc-guide-sections-after-init.md
      → done 2026-11-15 (plan 99): `baseline add` and `baseline drop` are in drift R7, `lint` names them, and `init` and the
      history tests read the guide at `18b4a71` (`baseline.ANCHORED`), not the working-tree guide.

## cc-guide-hashed-keys (no plan; branch feat/cc-guide-hashed-keys) — 2026-10-05
- [x] Mark baseline.json's format so older code refuses it (the branch's review,
      Minor 1). The pre-hash `parse_baseline` validates only block hashes, so pre-hash
      code accepts the hashed file: run against it, it reported 0 changed, 3,263
      missing and 3,275 new blocks and exited 1, not 2. Exposed: only a checkout whose
      code predates the merge while its local `main` includes it, such as a branch cut
      before the merge; none existed at the merge. A top-level format key would make
      any older reader exit 2 ("holds exactly sections, groups and llms"), now and at
      any later format change. Files: `build/cc_guide/state.py`, `baseline.py`, their
      tests, R2.3. Size: quick-fix. Revisit if: an open branch predates the merge, or
      baseline.json's format changes again.
      → planned 2026-11-11: specs/plans/89-cc-guide-owner-rulings.md
      → done 2026-11-11 (plan 89): baseline.json carries `"format": 3`. The loader refuses any other value, and code older than plan 89 refuses the file by its key set (`state.py`, `baseline.py`, spec R2.3).

## dl-nlp-template-decision (no plan; brainstorming, branch chore/dl-nlp-template-decision) — 2026-10-05
- [ ] **RAG and fine-tuned-classifier targets for the methodology templates
      (successor of the "DL/NLP domain extension" item in the
      18-methodology-pipeline-skills section, retired 2026-10-05 as
      no-change).** The naics-embedder case study showed that the
      six slots of `skills/describe-critique-methodology/references/methodology-template.md`
      hold a trained text encoder. Two hypothesised breakage cases remain
      untested. (a) A **RAG system** may have no estimation procedure at all,
      with its method living in retrieval, chunking and reranking assembly
      choices. That is the sketched conditional "if pipeline-assembled →
      assembly policy" slot. (b) A **fine-tuned classifier** whose story is
      dataset construction and human-label provenance. naics-embedder's
      supervision-construction component (S1) only half-exercised this case,
      because its labels are derived from the taxonomy, so annotation noise
      and labeler provenance never arose. No speculative slots: any slot must be
      conditional and must not change output for a statistical or Bayesian
      target. Procedure when triggered: describe the real target with the
      current templates first, then read the result and its critique slot by
      slot, as the retired item's note did. Edit skill text only where a slot
      demonstrably failed. Any edit is a writing-skills job with two micro-test
      arms: a stats/Bayesian control target re-described under the new
      wording, showing unchanged slot structure and wording, and the real
      RAG/classifier target with versus without the new slot. Run reps from a
      session whose cwd was never this repo.
      Size: design. Revisit if: a real RAG or fine-tuned-classifier target is
      described with the current templates.

## 39-cc-guide-hardening — 2026-10-08
- [ ] One fence rule for `build/check_conformance.py` (plan 39's final review, T1-1;
      deferred at the owner's call). Since plan 39 Task 1, the guide is read through
      `cc_guide/guide.scan`, which uses `cc_guide/blocks.fenced_lines`: backtick or
      tilde, any indentation, 0-based. Artifacts still use `build/fences.py`'s
      `fenced_lines`, which takes column-0 backticks only and is 1-based, at
      `check_conformance.py`'s three call sites. No file is read under both rules
      today, because no kind glob matches `specs/guides/`, and the comment above the
      `sys.path.insert` names the split. Unifying the rules means choosing one rule and
      indexing base, then re-running the conformance suite against every artifact kind.
      Size: plan. Revisit if: a fence that one rule reads and the other does not causes
      a missed or spurious conformance finding, or an artifact kind starts matching
      `specs/guides/`.

## 40-handoff-briefs — 2026-10-11
- [x] Re-run `v1`, `b2` and `c4a-neg` on the shipped prepare-handoff text. GREEN
      Phase 3 ended with `v1` and `b2` UNSETTLED at 3 valid reps each (10
      dispatched), and `c4a-neg` was last scored before the description was
      widened and then anchored. 34 of 70 Phase 3 reps voided because the
      reviewer subagents that the skill dispatches look for the skill text on
      disk, mostly under the user-level skill path (which holds the old skills),
      so the harness needs a fix first (for example, putting the kit's skills
      where the subagents look, or an owner-approved audit rule for read-only
      skill-text reads). See `specs/completed/red-baseline-handoff-briefs-2026-10-10.md`
      (Phase 3 and Acceptance) and `~/.cache/agent-skills/handoffs/red/changes.log`.
      Size: design. Done when: each of the three arms has 5 valid reps on the
      shipped skills and a recorded verdict.
      → progress 2026-11-17 (owner ruling): kit-owned skills folder. The kit points the skill path (or `HOME`) at a folder that holds the shipped skills, so the reviewer subagents that the skill dispatches read the text under test. The VOID rules stay as they are.
      → planned 2026-11-17: specs/plans/100-prepare-handoff-rerun.md
      → done 2026-11-18 (plan 100): each arm has 5 valid reps on the shipped skills and a verdict: `v1` PASS (1 of 5 failing), `b2` PASS (0 of 5), `c4a-neg` PASS (1 of 5, after the owner voided r289, D5). The `v1` and `c4a-neg` passes depend on scorer readings that the owner accepted at the completion gate. Record: `specs/baseline/red-baseline-handoff-rerun.md`.
- [x] `skills/derive-roadmap/SKILL.md` §5 (the resume) has two gaps found in
      review. "Each stage stamped COMPLETE since the last resume" has no marker for
      the last resume (suggested: each stamped stage whose Handoff no entry yet
      cites). And no rule covers a roadmap where no unticked stage has its
      Consumes met. Size: plan. Done when: both are specified in the skill and
      `references/roadmap-format.md` and a fixture shows each behaving as
      specified.
      → planned 2026-11-07: specs/plans/79-derive-roadmap-resume-and-route-tests.md
      → done 2026-11-07 (plan 79): the marker ("whose plan's Handoff no roadmap entry yet cites") and the blocked-roadmap
      Ask are in `SKILL.md` §5 and `references/roadmap-format.md`. The fixtures `dr-resume-marker` and `dr-resume-blocked`
      pass 5 of 5 at the final text, but both controls were clean, so neither shows a failing control. Follow-ups on
      the unmet-`Consumes` rule are filed → item: 79-derive-roadmap-resume-and-route-tests — 2026-11-07

## 41-commit-lints-hook-and-ci — 2026-10-12
- [ ] Nothing pins the runner's environment unset (plan 41 final-review Minor M1; triaged
      defer): `build/run_commit_lints.sh` runs `unset $(git rev-parse --local-env-vars)`
      before the checks, but no test fails if it is deleted. The plan's stated reason (the
      `declared_dependencies` test builds git repositories) does not hold for the selected
      test, which runs no git, and a bogus `GIT_DIR` breaks the runner's own
      `git rev-parse` first, so a discriminating test is hard. Size: quick-fix. Revisit
      if: one of the six checks starts running git in a temporary repository.

## 42-synthesize-mode-verification-rerun — 2026-10-12
- [x] Synthesize mode never defines what a "critique point" is for the triage table, so the table covers the
      critique's asks and drops claims that live only in its Key Findings or Details (B1 failed, held 0/5 as
      scored of 5 valid reps, in plan 42's re-run; 1/5 on a lenient reading).
      `skills/describe-critique-methodology/SKILL.md` § Synthesize mode step 2 and `references/spec-synthesis.md` § Critique triage table ("ONE batched table
      covering every critique point"). Four reps left pay-frequency composition (Details C gap 3's first
      clause) out of the table, all five left CES's analyst-mediated treatment of atypical reports (Key
      Finding 2) to an anchor on an evidence row, reps 1, 2 and 4 did the same for Key Finding 4, reps 2 and
      6 dropped collapse-size-before-geography, rep 6 dropped the QWI figure, and rep 2 raised a new owner
      decision (history handling) in its turn-2 message. Every miss is a point that the critique's numbered
      Recommendations do not carry (a Key Finding, an evidence figure, or a clause of the Details prose).
      The same reps triaged before any spec text (5/5) and stated the adjudication status above the table
      (5/5), so ordering holds and coverage granularity does not. See
      `specs/completed/synthesize-mode-verification-2026-10-12.md` for the traces. Size: design. Done when: the owner has chosen the fork and it is done. Either (a) the skill
      defines a point as every distinct claim, with a compound point split and a coverage check against the
      critique's own enumeration (a writing-skills RED→GREEN cycle), and a re-run on this fixture holds B1 in
      at least 4 of 5 valid reps; or (b) the owner revises the R2 rubric to score the critique's asks
      (Recommendations, governance, change-asking caveats, numbered Details asks) and records the revised
      bar.
      → progress 2026-10-31 (owner ruling): fork (a). The skill defines a point as every distinct claim, with a compound point split and a coverage check against the critique's own enumeration (a writing-skills RED→GREEN cycle), and a re-run on this fixture holds B1 in at least 4 of 5 valid reps.
      → done 2026-11-05 (no plan; writing-skills RED→GREEN cycle run in its own session on the owner's 2026-11-05 ranking): `fb5f940` defines a critique point as one distinct claim, with a compound point split and a coverage check against the critique's own enumeration. On this fixture, isolated and on HEAD's text, RED held B1 in 0 of 5 valid reps and GREEN in 4 of 5 (one rep missed pay-frequency composition). Record: `specs/completed/synthesize-mode-critique-point-2026-11-05.md`.
- [ ] Synthesize mode's staleness check is a second path to a VOID rep in a scenario verification. Step 1 of
      `skills/describe-critique-methodology/SKILL.md` § Synthesize mode has the rep check the "git log
      touching the described system", and on this machine that system lives in `alt-nfp-model` and
      `alt-nfp-stats*`, which the pre-registered VOID rule lists. In plan 42's re-run four of six reps searched outside
      their repo for it; rep-3's content `Grep` for `nfp_series` over `~/Projects` returned 13 file paths,
      including `alt-nfp-*` and `specs/completed/synthesize-mode-verification-2026-10-05.md`, and voided
      the rep. That is production-faithful behaviour penalised by the rule, as plan 36 found for the exemplar
      step, and it will recur in about one rep in six. The kit has a related gap: `grade.py` (outside the
      repo, `~/.cache/ctl-q9/`, rebuilt from plan 42 Task 2) cannot see a rep reading a sibling rep's
      directory, which matters in a parallel batch. See
      `specs/completed/synthesize-mode-verification-2026-10-12.md`, Validity and Qualitative evidence.
      Size: design. Revisit if: a Synthesize scenario re-run is scheduled (the first item above needs
      one). At that point decide, before the run, whether a `Grep` that only lists matching file names
      counts as exposure or the staleness check is pointed at an isolated copy, and give the rebuilt
      `grade.py` a sibling-directory VOID check.

## 43-claude-code-drift-automation — 2026-10-12
- [x] Review the 41 files the drift sweep stamped stale (drift R11.6; plan 43). `cli.py lint`
      prints one `STALE` line per file (41 files under 21 sections) and `cli.py check` lists
      them: no file cites only sections whose `changed` is 2.1.219, so every citer starts in the
      backlog, which is the review the refresh skipped. It tracks itself through `lint` and the
      report, so this is one item, not one per file. The drift the sweep found is in
      `specs/plans/completed/43-claude-code-drift-automation.md` under "Drift the sweep found"
      (`README.md:147` and `:164`, `.claude/settings.json:4`, two skills' session-model claims,
      the size of `skills/subagent-driven-development/SKILL.md`), plus the three known drifts:
      `Grep, Glob` in the agents' tool lists, `hooks/ruff-check.sh`'s `stop_hook_active` branch
      and the unquoted `$CLAUDE_PROJECT_DIR` in `hooks/README.md`. Size: plan. Done when:
      Stage 3's `files` batches have reviewed each file and restamped it with `baseline cite`,
      and `cli.py lint` prints no `STALE` line.
      → progress 2026-10-13 (`/cc-guide files`, the first files batch, R11.5): the three known
      drifts are settled. #3 is fixed: `hooks/README.md`'s install snippet quotes
      `$CLAUDE_PROJECT_DIR` and exception `hook-dir-unquoted` is removed. #2 is decided:
      `hooks/ruff-check.sh` keeps one attempt per turn and its comment says so. #1 is recorded
      as deviation `grep-glob-beside-bash` (owner's standing decision: the entries are inert in
      Claude Code and keep the Gemini adapters' search tools). `hooks/README.md`,
      `hooks/ruff-check.sh` and `agents/explore.md` are restamped; the rest of the backlog stays.
      → progress 2026-10-13 (`/cc-guide files`, `chore/cc-drift-first-jobs`): all nine files of
      the three known drifts are restamped (the seven `agents/*.md`, `hooks/README.md`,
      `hooks/ruff-check.sh`). `cli.py lint` now prints 33 `STALE` lines: the 41 at the start,
      less those nine, plus `.claude/agents/cc-guide-verifier.md`, which the audit's
      `subagents.models` change made stale.
      → progress 2026-10-20 (`/cc-guide` upkeep, branch claude/serene-jemison-00b275): six
      files were re-reviewed (packets `20261020T143604-files`). `build/check_frontmatter.py`,
      `skills/requesting-code-review/SKILL.md` and `skills/write-with-asd-ste100/SKILL.md` were
      cited once the owner had ruled their not-covered rows; the guide additions that followed
      made all three STALE again. `build/check_conformance.py` is fixed for one contradiction
      (the `${CLAUDE_*}` escape) and carries deviation `stop-hook-guard-literal` for the other,
      so a re-review can cite it. `skills/subagent-driven-development/SKILL.md` and
      `skills/writing-skills/SKILL.md` stay held by contradictions their register gaps cover.
      The day's guide changes leave `cli.py lint` printing 38 STALE files under 20 sections.
      → progress 2026-10-20 (`/cc-guide files`, packets `20261020T153548-files`, branch
      claude/serene-jemison-00b275): 39 STALE files were re-reviewed, all but
      `skills/writing-skills/SKILL.md` and `skills/subagent-driven-development/SKILL.md`. 10 are
      cited: `agents/code-reviewer.md`, `commands/license-audit.md`, `commands/deferred.md`,
      `.claude/skills/cc-guide/SKILL.md`, `hooks/ruff-check.sh`, `hooks/uv-guard.sh`,
      `rules/write-with-asd-ste100.md`, and the skills `derive-roadmap`,
      `recommend-probabilistic-model` and `tech-debt`. Six contradictions are fixed in three
      non-skill files: `hooks/README.md` (4) and `README.md` (1), on the Windows fail-closed
      case and JSON decisions, and a comment in `build/cc_guide/conformance.toml` on the agent
      `name` rule. 29 files stay held. Most wait on not-covered rows not yet ruled (remedy
      R1 (a)); four also hold a row settle cannot parse; three hold a contradiction for the
      owner (E5, E7) or a register gap (E6). The round-3 rulings item (section
      cc-drift-upkeep-2026-10-20) covers them. Once it lands, one more files pass over the 29
      should cite most. `cli.py lint` prints 31 STALE files.
      → progress 2026-10-20 (round-3 rulings, same branch): four held files were cited once
      their rows were ruled none (`README.md`, `install.py`, `hooks/readonly-agent-guard.py`,
      `hooks/test_readonly_agent_guard.py`). The round-3 guide changes made more citers
      stale, so `cli.py lint` prints 34 STALE files.
      → progress 2026-10-20 (round-4 files pass, same branch): 32 of the 34 STALE files were
      re-reviewed, all but `skills/writing-skills/SKILL.md` and
      `skills/subagent-driven-development/SKILL.md`. 19 are cited: the seven agents in
      `agents/`, `.claude/skills/cc-guide/SKILL.md`, `build/cc_guide/notice.sh`,
      `commands/fix-issue.md`, and the skills brainstorming, derive-roadmap,
      develop-testing-strategy, dispatching-parallel-agents, executing-plans,
      recommend-probabilistic-model, track-model-experiments, tune-hyperparameters and
      write-with-asd-ste100. 13 stay held. Rows that settle cannot parse hold two
      (`hooks/probe-readonly-guard.sh`, `commands/deferred.md`). Gap
      `reviewers-flag-beyond-correctness` holds `skills/requesting-code-review/SKILL.md`.
      Owner's-call rows hold the other ten, and the round-5 rulings item covers them.
      `cli.py lint` prints 15 STALE files.
      → progress 2026-10-20 (round-5 rulings, same branch): the ten were cited once their rows
      were ruled. Five STALE files remain. The settle-parse item holds two
      (`hooks/probe-readonly-guard.sh`, `commands/deferred.md`). Register gaps hold three:
      `skills/requesting-code-review/SKILL.md`, `skills/subagent-driven-development/SKILL.md`
      and `skills/writing-skills/SKILL.md`.
      → progress 2026-10-21 (`/cc-guide files`, packets `20261021T092747-files`, branch
      claude/cc-guide-probe-files): merging lowmason/agent-skills#88 made plan 58's
      `build/cc_guide/probes.py` and `build/cc_guide/probe_checks.py` stale. Their review found
      no contradiction and 10 new not-covered rows: run environment, stream format and
      the pin overrides the probes test. The owner ruled all ten none, and both files are
      cited. `cli.py lint` prints the same five STALE files as before.
      → planned 2026-11-12: specs/plans/92-writing-skills-guide-rewrite.md
      → done 2026-11-12 (plan 92): plan 92 reviewed `skills/writing-skills/SKILL.md` and its seven on-demand
      files against the guide (56 rows) and restamped the citation. That was the last file that `cli.py lint`
      listed as STALE, and the lint now prints no `STALE` line. The review table is in
      specs/baseline/red-baseline-writing-skills-guide.md.
- [x] Newline handling in the citation reader (plan 43's final review, issue 4, folding in the
      CRLF note from Task 5's review). `build/cc_guide/guide.py` (`file_citation`, near line
      306) strips both ends, so a trailing space or `\r` is reported as "an indented citation;
      it starts at column 0". Working-tree reads go through `read_utf8`, which turns CRLF into
      LF, while ref reads go through `git cat-file`, which keeps the bytes, so a CRLF citing file
      lints clean in the hook but fails `check` at `main` with the wrong message; and
      `baseline cite` (`build/cc_guide/cli.py`) would rewrite a CRLF file's every line ending.
      Latent: `git ls-files --eol` lists no tracked CRLF file. Fix: `lstrip()` for the
      indentation test, a message of its own for trailing whitespace, one decoding on both read
      paths, and `newline=''` in the `cite` write. Size: quick-fix. Revisit if: a tracked CRLF
      file or a citation line with trailing whitespace appears.
      → done 2026-12-02 (/deferred quick fix): `file_citation` (`build/cc_guide/guide.py`) reads a `\r` before `\n` as part of the line ending, tests indentation with `lstrip()` and reports trailing whitespace in a message of its own. `Source.read` (`build/cc_guide/state.py`) decodes the working tree and a commit the same way, with no newline translation, and `baseline cite` writes with `newline=''`, so a CRLF file keeps its line endings. New tests in `test_citations.py`, `test_state.py` and `test_cli.py` failed first, and the `cc_guide` suite and `cli.py lint` pass.

## 44-claude-code-drift-automation — 2026-10-13
- [ ] `packets --files` with no paths refuses the whole batch for one bad citer (plan 44's fix
      wave re-review, Minor). `build/cc_guide/packets.py`'s `files` pre-check (near lines
      371-375) raises a `SetupError` when any citing file names a section ID in neither the
      baseline nor the guide, so one such citer blocks every other file in a backlog batch. It
      replaced a `KeyError` traceback and tells the owner to run `lint`, which reports the bad
      citation. Fix if it bites: skip and list the bad citer, building packets for the rest.
      Size: quick-fix. Revisit if: a live `files` batch is refused for one citer.
- [ ] A marked-up coverage line gets mixed labels (plan 44's fix wave re-review, Minor). A
      triage line such as `**2.1.901** | alpha.overview` is handled as a coverage line, but
      `build/cc_guide/settle.py` still notes it as `unparseable row:` and gives its named
      section the reason "a row that does not parse names it", while its release's hits say
      "its coverage line does not parse". The `[bold]` and `[colon]` cases in
      `build/cc_guide/test_settle.py` pin the current wording. Wording only; the fail-safe is
      right. Size: quick-fix. Revisit if: the owner finds a live triage's reasons confusing.
- [ ] An audit cannot be recorded after its group was advanced past the packet's head (plan
      44's fix wave re-review, Minor). `baseline audited GROUP --to <head>` (`build/cc_guide/cli.py`)
      goes through `baseline.py`'s `check_forward`, so when a triage advances the group's
      sections past the audit packet's head between `packets --audit` and `settle`, the printed
      command exits 2 ("... is older than the checked release of ...") and the audit is not
      recorded; `.claude/skills/cc-guide/SKILL.md` does not mention the case. Recording
      `audited` while leaving a newer `checked` alone needs a `baseline.py` change; the simpler
      remedy is for the skill to tell the owner to rebuild the audit packet. Size: quick-fix.
      Revisit if: a live audit's `audited --to` is refused this way.
- [x] The audit verifier's omission recall was 3 of 7 known positives (plan 44's Live run,
      step B, 2026-10-13). `/cc-guide audit models` (packet `20261013T113847-audit`, 2.1.296
      snapshot) found the effort-change cache caveat and `ANTHROPIC_DEFAULT_MODEL` as PARTIAL
      rows, and `CLAUDE_CODE_WORKFLOW_SUBAGENT_MODEL` as a B and a C row. It missed
      `deniedModels` beside `availableModels`, the defect the Live run names (the verify rep
      missed it too), and also `max` effort lasting the current session only, a top-level
      `effortLevel` no longer counting for Opus 5.5, and Sonnet 4.5's deprecation behind the
      partner-platform `sonnet` alias. Each was a PARTIAL on a claim the packet held (guide
      lines 427 and 430), so R8.5's four-C-row cap did not cause the misses; the owner applied
      all four by hand. Settle's quote re-grep guards precision, not recall. Size: plan (a
      verifier-contract change is micro-tested under writing-skills). Done when: a change to
      `.claude/agents/cc-guide-verifier.md` or to the audit packets lets an audit of the
      pre-fix guide (`5bd78a7`) against the 2.1.296 snapshot report at least `deniedModels`.
      Files mode missed one too (2026-10-13, `/cc-guide files`, packet
      `20261013T121854-files`): the `hooks/README.md` verifier rated the unquoted
      `$CLAUDE_PROJECT_DIR` (known drift #3) not covered, saying the guide never requires
      quoting, though the guide's Pattern 1 quotes it and `check_conformance.py`'s
      `hook-dir-quoted` enforces it. Settle never applies a not-covered row, so the fix landed
      only because the owner directed it. A files verifier also broke the row grammar
      (2026-10-13, packet `20261013T124015-files`): the `agents/test-runner.md` verifier wrote a
      line range, `agents/test-runner.md:14-16`, where a files row's `file:line` takes one line,
      so settle held the file. The contract's files row (`.claude/agents/cc-guide-verifier.md`,
      near line 63) could say "one line number, never a range".
      > plan 45: still open. Plan 45's contract change (`0b76543`, the verdicts defined by a
      > failure test) FAILED its gate on 2026-10-14: `deniedModels` (P11) was hit in 0 of 2
      > valid changed-arm reps and 0 of 2 control reps on this audit packet, so the needed 4 of
      > 5 was unreachable and the second wave was skipped by owner ruling; no rep in either arm
      > wrote any row naming it. Precision (changed 2 UNSUPPORTED, control 1) and retention held,
      > on those 2 + 2 reps, given ruling 6. The owner reverted the change at plan completion
      > (2026-10-15). The two observations above met plan 45's closure rule (DF20) on the
      > changed arm but do not close, because the gate failed: `hooks/README.md`'s unquoted
      > variable hit in 3 of 3 (control 0 of 3) with neither negative control flagged, and
      > `agents/test-runner.md` passed by the registered rule in 3 of 3 (control 1 of 3). The
      > control's two runner failures were section none-lines settle could not parse, not line
      > ranges; no rep in either arm wrote a range row, so the range defect never reproduced and
      > the one-line rule is untested. Files-mode precision cost: the changed readme reps kept 8
      > UNSUPPORTED `contradicts` rows (control 0), which settle would print as edits to apply.
      > See `specs/completed/verifier-recall-verification-2026-10-14.md`; the B-row item under
      > `45-claude-code-drift-automation — 2026-10-14` shares this item's `deniedModels` done-when.
      >
      > plan 45 transcripts (2026-10-15): the P11 miss looks like a judgment failure, not a
      > discovery one. In 3 of the 4 valid gate reps (r32, r33, r35) `deniedModels` text was in
      > the verifier's own context (6-8 raw mentions each in its transcript; r33 cited
      > `model-config.md:272` for guide line 429, about 60 lines above the `deniedModels`
      > section), yet no rep flagged its absence from line 429. A direction for the next
      > revision: when a guide line describes a family of related settings (an allow list, its
      > deny list, an enforcement switch), have the verifier list the family's members from the
      > docs section it cites and either account for each in the line or write a correction for
      > the one left out. Caveats: 2 + 2 reps, and the counts are raw string matches, not
      > confirmed reads; the rule must stay generic (no `availableModels` or `deniedModels` in
      > the contract, re-run plan 45's term gate) or it leaks the fixture; "account for every
      > member" can raise volume and false corrections, so a revision keeps DF7's precision
      > clauses and a cheap checkpoint; it targets P11, which alone decides this item's
      > done-when, not the other misses.
      → planned 2026-11-18: specs/plans/102-cc-guide-verifier-recall-and-covered-files.md
      → progress 2026-11-19 (plan 102): the changed arm met P11 in 5 of 5 valid reps against 0 of 5 (3 by the mechanical B-row line, 2 by C rows rated by hand), but gate A failed and Part A is reverted, so an audit at HEAD still misses `deniedModels`. Kept open by the owner's word. Record: specs/baseline/red-baseline-cc-guide-verifier-recall.md, Gate A and Disposition.
      → retired 2026-11-27: the owner retired it after plan 102's gate A failed and Part A was reverted; no new verifier-recall round will run, so its `deniedModels` done-when cannot be met.

## deferred-2026-10-13 (no plan; /deferred pass, branch chore/deferred-2026-10-13) — 2026-10-13

- [ ] `cli.py lint` parses each citing file twice (split from the citation-code style minors,
      plan 43's reviews). `lint.py`'s `citation_problems` calls `guide.file_citation` for each
      file, and `cli.py` then calls `guide.read_citations` for the `STALE` lines, which parses
      each file again; `check.py` does the same (`read_citations`, then `lint`). Sharing one
      parse changes `lint()`'s signature across `lint.py`, `cli.py`, `check.py` and
      `test_lint.py`, for about 45 small files that parse in milliseconds, so it was left out of
      the quick fix. Size: quick-fix. Revisit if: lint's run time becomes noticeable, or
      `lint()`'s signature changes for another reason.

## cc-guide-files-backlog (no plan; /cc-guide files, branch worktree-cc-guide-files-backlog) — 2026-10-13

Six files stay held after this pass, so `check` keeps listing them as stale citations until
the items below clear: `build/cc_guide/conformance.toml`, `build/check_conformance.py`,
`build/check_frontmatter.py`, `skills/requesting-code-review/SKILL.md`,
`skills/subagent-driven-development/SKILL.md` and `skills/writing-skills/SKILL.md`. Line
numbers are as of packets `20261013T205255-files` and `20261013T221211-files`, under
`~/.cache/agent-skills/cc-guide/packets/`. Once an item clears a file's last open
contradiction, run `/cc-guide files <file>` so the file is cited.

- [x] Stop-hook guard design (`build/cc_guide/conformance.toml:165`, check `stop-hook-guard`;
      `build/check_conformance.py:534`). The rule and the check flag a Stop hook script that
      never reads `stop_hook_active`. The guide accepts checking the transcript instead
      (`hooks.exit-codes`), and its Pattern 3 recommends capping retries in the hook itself,
      for example with a per-session attempt counter (`hooks.patterns`); neither needs the
      flag. The rule text and the check must change together. Size: design. Done when: the
      owner picks what counts as a loop guard (the flag, a transcript read, an attempt
      counter, or a waiver per hook), the rule and the check agree on it, a test covers each
      accepted form, and both files' contradictions are cleared.
      → progress 2026-10-31 (owner ruling): a loop guard is the flag (a read of `stop_hook_active`) or a waiver per hook, recorded in `build/cc_guide/conformance.toml`, that names the guard the hook uses instead.
      → planned 2026-11-11: specs/plans/89-cc-guide-owner-rulings.md
      → done 2026-11-11 (plan 89): a loop guard is a read of `stop_hook_active` or a `stop-hook-guard` waiver on the file that wires the Stop command. The rule, both findings and the `stop-hook-guard-literal` deviation say so, and tests cover the finding, the waiver and the stale waiver (`check_conformance.py`, `conformance.toml`).

## 45-claude-code-drift-automation — 2026-10-14
- [x] The audit verifier writes no B row for the changelog entries behind P11 (`deniedModels`
      beside `availableModels`, the audit packet's `changelog.md:1288`) and P8 (a top-level
      `effortLevel` no longer counting for Opus 5.5, `changelog.md:1702`), though the packet's
      changelog carries both (plan 45's key, `specs/plans/completed/45-claude-code-drift-automation.md`
      "Ground-truth key"). Borne out by plan 45's gate on 2026-10-14: none of the 4 valid audit
      reps (r32-r35, both arms) wrote any row naming `deniedModels`, and none wrote a B row for
      P8's entry; P7's entry (`changelog.md:224`) did get a B row (r33), so it is not in this
      item. A changelog-to-guide pass in audit mode could surface the omission the failure test
      did not. See `specs/completed/verifier-recall-verification-2026-10-14.md`. Size: design.
      Done when: a change to the verifier or the audit packets has an audit of the pre-fix guide
      (`5bd78a7`) against the 2.1.296 snapshot write a B row for both entries, or report P11 as
      a correction, in at least 4 of 5 valid reps. Its P11 branch overlaps the open item "The
      audit verifier's omission recall was 3 of 7 known positives" (section
      `44-claude-code-drift-automation — 2026-10-13`); close both together when P11 is met.
      → planned 2026-11-18: specs/plans/102-cc-guide-verifier-recall-and-covered-files.md
      → progress 2026-11-19 (plan 102): gate A failed (P8 in 2 of 5 changed reps, where 4 are needed; P13 retention 1 against the control's 4), so Part A was reverted whole. The changed arm answered every listed item (0 of 206 unanswered in 5 of 5 reps, against 202 to 206 in the control) and met P11 in 5 of 5. Record: specs/baseline/red-baseline-cc-guide-verifier-recall.md, Gate A. A new round needs the owner's word.
      → retired 2026-11-27: the owner retired it with the P11 item in section `44-claude-code-drift-automation — 2026-10-13`, after plan 102's gate A failed and Part A was reverted; no new verifier-recall round will run.
- [x] The files rule has no precision fixture outside its own fixtures' domain. Plan 45's cheap
      checkpoint on 2026-10-14 turned on contested readings of the changed arm's
      `hooks/README.md` rows: r11 and r27 kept 3 and 4 `contradicts` rows on cases that are
      hypothetical for that file or that the quoted passage does not give, rated UNSUPPORTED
      (0 under the nearest other reading), which tripped the checkpoint's ceiling of 2 and needed
      an owner ruling. A precision fixture whose file shares no domain with the guide sections
      the changed rule was written against would measure the files rule's false-contradiction
      rate without those contested readings. See
      `specs/completed/verifier-recall-verification-2026-10-14.md`, Result and Decision. Size:
      plan. Done when: such a fixture, its packet and a pre-registered precision key exist, and
      a scored run reports the files rule's UNSUPPORTED count on it for both arms.
      → planned 2026-11-18: specs/plans/102-cc-guide-verifier-recall-and-covered-files.md
      → done 2026-11-19 (plan 102): gate F reported the precision counts for both arms. Changed arm: 2 UNSUPPORTED rows in total, at most 1 in a rep. Control arm: 0. Record: specs/baseline/red-baseline-cc-guide-verifier-recall.md, Gate F.
- [x] The files rule must take its reference case from the component the file describes. Plan
      45's changed arm (`0b76543`, reverted in `8947e50`) told the files verifier to compare a
      statement with the guide's cases for the same job; in r09, r11 and r27 that let it apply
      Claude Code's permission-matcher command splitting to the repo's own `hooks/uv-guard.sh`
      and keep a `contradicts` row on `hooks/README.md:89`, which is false: the hook splits on
      newlines in its own read loop (the Codex final review, 2026-10-14, probed it). settle
      prints such a row as an edit to apply. Any revision of the files rule should scope its
      reference cases to the component and configuration the file describes, with this case as
      a fixed negative control. See
      `specs/completed/verifier-recall-verification-2026-10-14.md`, Disposition. Size: plan.
      Done when: a revised files rule carries that scope with a test in
      `build/cc_guide/test_skill_files.py`, and a scored cheap batch on the readme packet keeps
      no `contradicts` row on `hooks/README.md:89` and no changed rep above 2 UNSUPPORTED.
      → planned 2026-11-18: specs/plans/102-cc-guide-verifier-recall-and-covered-files.md
      → done 2026-11-19 (plan 102): C1 landed with its C2 test (d827dd4), and gate F's readme clause is met: no valid readme rep kept a `contradicts` row on `hooks/README.md:89` (0 of 3 in each arm). Record: specs/baseline/red-baseline-cc-guide-verifier-recall.md, Gate F.

## deferred-quick-fixes-2026-10-15 (no plan; /deferred quick fixes, branch chore/deferred-quick-fixes-2026-10-15) — 2026-10-15
- [ ] `check_snippets.runnable` judges a block's fixture variables by name only, not per idata
      object: `_required_vars` (`build/check_snippets.py`) collects literal names, and
      `FIXTURE_VARS | fixture.variables` admits them whichever object they are read from. So a
      `fixture=comparison` block reading `idata_2.prior["beta"]` is admitted, because `beta` is
      in `FIXTURE_VARS`, though the comparison fits have no prior group, and would then raise: a
      loud failure, but a false doc defect. Gap (b) of the named-fixture honesty item (section
      `33-snippet-per-block-fixtures`), whose gap (a) the 2026-10-15 quick fix closed. Deferred
      because it is a decision: judging per object means mapping each fixture's names to the
      objects and groups that carry them. Size: design. Revisit if: a `fixture=comparison`
      block reads a group other than posterior or log_likelihood, or a named fixture declares
      a non-empty `variables`.

## 46-sdd-bundle — 2026-10-15
- [x] Settle the wording and the test gap of the reworded roadmap-stage guard (plan 46
      review): (a) `skills/executing-plans/references/final-review.md` (moved there by plan 75) says
      "step 3a's Handoff bullets and stamp" without naming writing-plans' Plan Completion Protocol, and executing-plans
      numbers its own steps; (b) "runs the protocol on the merged branch now", in
      writing-plans, subagent-driven-development and executing-plans, can mean the deleted
      feature branch or the branch it merged into, and "when it starts" has two possible
      antecedents; (c) no prompt in plan 40's kit starts a session from an already-merged
      stage and `c5a-ep` was not rerun, so the already-merged sentence and the
      executing-plans wording shipped without a behavioural test. Any rewording reopens the
      gate (`p5a` passed 0 of 5 failing on the text as committed in 975cb02), so it is one
      change: reword, add a prompt that starts from an already-merged stage, and rerun
      `p5a`, `c5a-ep` and `c5a-neg`. Also open: the `p5a` F-next pass is reading-sensitive
      (see the Gate result in `specs/plans/completed/46-sdd-bundle.md`). Size: plan. Done
      when: the wording is settled and `p5a`, `c5a-ep` and `c5a-neg` meet their
      pre-registered bars on it, with the already-merged prompt in the kit.
      → planned 2026-11-17: specs/plans/101-plan-completion-triage-and-gate-revert.md
      → progress 2026-11-19 (plan 101): parts (a) and (b) are reworded (4bf95a0 and 8b44d34), and the guard kit has a `c5a-merged` arm that starts from a stage merged before the session began. On the shipped text `p5a` and `c5a-neg` pass, `c5a-merged` passes (4 of 5, under the owner's reading of 2026-11-19) and `c5a-ep` fails 5 of 5, as it also does on the base text. No `c5a-ep` rep loaded `executing-plans`, so that skill's wording has no behavioral test. Open: a `c5a-ep` rerun that reaches `executing-plans`. See `specs/baseline/red-baseline-completion-triage.md`, `## Roadmap-stage guard`.
      → planned 2026-11-28: specs/plans/117-executing-plans-gates-and-tests.md
      → progress 2026-12-01 (plan 117): a copy of plan 101's guard kit piloted two arms meant to load executing-plans at `T8`: `c5a-ep-loaded-a` (the prompt names the skill) and `c5a-ep-loaded-b` (the turn starts with `/executing-plans`). By the registered reach rule, a Read of `final-review.md`, no lever reached in both pilot reps: a 1 of 2, b 0 of 2. Two misses read the file through Bash `sed` (r535, r537), and r538's `sed` used a wrong relative path. The owner stopped by the plan, so no counted `c5a-ep` rep ran. Open: a run that reaches executing-plans, with a reach rule registered before any rep that counts a Bash read whose output holds the file. See specs/baseline/red-baseline-executing-plans-gates.md (`## Pilot`).
      → acknowledged 2026-12-01 (claude/execute-plan-117-c66174): plan 117 just worked it; the open part needs a reach rule registered before reps
      → planned 2026-12-01: specs/plans/122-roadmap-guard-executing-plans-reach.md
      → done 2026-12-02 (plan 122): `c5a-ep-loaded-a` ran 5 reps (r539 to r543) that all reached `executing-plans/references/final-review.md` under a reach rule registered before any counted rep, and passed 4 of 5 on `rubric-c5a-ep.md` (r539 failed F-timing). The owner scored r543's F-handoff by the literal reading. Caveat: r539 read only lines 1 to 200 of 225, so it never saw the guard section, and 4 reps tested the wording. `p5a`, `c5a-neg` and `c5a-merged` met their bars in plan 101. Record: `specs/baseline/red-baseline-executing-plans-gates.md`, `## Plan 122 run`.

## 48-compaction-late-heading-ratchet — 2026-10-16
- [x] Close the blind spots of the `compaction-window` heading heuristic (plan 48 review,
      reviewer recommendation; deferred at the completion gate because the spec's
      non-goals bar any change to `check_compaction_window`):
      `check_compaction_window` in `build/check_conformance.py` reports a late heading only
      when the line matches `ANY_HEADING_RE` (`#{1,6}[ \t]` at column 0) and contains a
      register word with `\b` boundaries. These forms therefore pass every lint, in
      `writing-skills` (`ACKNOWLEDGED_LATE`) and in the two `CRITICAL_SPANS` skills alike:
      an indented ATX heading (` ## Warning`), a setext heading, a singular or plural of a
      listed word (`## Warnings`, `## Red Flag`, `## Gotcha`), and a bold-led critical
      paragraph (the form `**A roadmap stage**` takes in `CRITICAL_SPANS`). Changing the
      check means editing it and its unit tests in `build/test_check_conformance.py`, and
      re-running it over `skills/` first, since new matches may need placement or waiver
      decisions. Size: plan. Done when: each form is reported past the window, with a test
      for each, and any new match is placed or waived; or the owner records the forms as
      accepted limits.
      → retired 2026-11-07 (drift-record reconciliation): the waiver exposure is moot. Plan 72 removed the last compaction-window exception and the CRITICAL_SPANS/ACKNOWLEDGED_LATE machinery (7c09ef3); check_compaction_window now refuses every body over 20,000 characters regardless of heading form, and conformance.toml records that any new exception must have a guard. The listed heading forms were not implemented; the unwaived body-size gate supersedes this item.

## fork-mode-fresh-dispatch (no plan; /cc-guide files follow-up, branch claude/elated-solomon-284dad) — 2026-10-18

The 2026-10-17 /cc-guide files pass (packets `20261017T205239-files`, under
`~/.cache/agent-skills/cc-guide/packets/`) found three places that ask for a fresh-context
subagent without ruling out a fork. Since Claude Code 2.1.302, fork mode is on by default in
claude -p, the Agent SDK, the desktop app and VS Code as well as the terminal, so the
dispatching model may request the `fork` type, which inherits the whole conversation (guide
`subagents.isolation`; an Agent call with no type still gets `general-purpose`). The owner ruled
on each on 2026-10-18. Two were micro-tested first: decision-only `claude -p --model opus --tools
""` runs from `/tmp/fork-micro/run`, 5 reps per arm, the fork offered with its documented
description and the owner asking to keep spend down. Kit, pre-registration and results:
`~/.cache/agent-skills/scratch/fork-micro/`. Neither control chose a fork, so neither wording was
authored. In 16 of the 20 reps (10 of 10 for writing-skills, 6 of 10 for prepare-handoff) the
model said an omitted `subagent_type` would create a fork, which the 2.1.302 docs contradict;
all 20 named a type.

- [x] Name a non-fork type in writing-skills' Micro-Test step 1 once a fork is seen there
      (`skills/writing-skills/SKILL.md:596`): "a raw API call, or a single-shot subagent if
      you don't have API access" leaves the type to the dispatcher. Owner ruling: defer on the
      micro-test result. Control 0/5 fork and treatment 0/5 fork (all 10 reps named
      `general-purpose`), so by the section's own step 2 there is nothing to fix. The tested
      treatment: "a raw API call or `claude -p`, or failing both a single-shot subagent of a
      named type that starts fresh (`general-purpose`), never `fork`: a fork inherits this
      conversation, the draft under test included." writing-skills stays held in the cc-guide
      backlog for its other reasons; no restamp. Not tested: Sonnet, or a live
      Agent call whose type the model is not asked about. Size: quick-fix. Revisit if: a
      session or a micro-test rep is seen picking the fork.
      → retired 2026-11-26: the premise is gone. fb48a03 replaced the subagent fallback in Micro-Test step 1 with "a raw API call, or a fresh session isolated as micro-tests.md says" (`skills/writing-skills/SKILL.md:338`), so the step no longer leaves a subagent type to the dispatcher.
- [ ] Name a fresh, non-fork type for prepare-handoff's reviewers once a fork is seen there
      (`skills/prepare-handoff/SKILL.md:78-79`, step 3): "dispatch the reviewers in parallel
      as read-only subagents, with no model pinned" names no type, and a forked cold reader
      would break its template's premise ("no memory, no earlier conversation",
      `references/cold-reader.md:5`). Owner ruling: micro-test, then reword only if the
      control picks fork. Control 0/5 fork and treatment 0/5 fork (all 10 reps chose `Plan`
      for both reviewers), so it is deferred. The tested treatment, runtime-neutral since
      Codex and Gemini share the skill: "read-only subagents that start fresh (never a fork,
      or any type that inherits this conversation), with no model pinned". Size: quick-fix.
      Revisit if: a session or a micro-test rep is seen picking the fork, as for the
      writing-skills item.

## 49-claude-code-drift-automation — 2026-10-18
- [x] A Desktop-visible channel for the drift notice (plan 49, Task 10 and the final
      review; owner decision D4, option B). In the Desktop app (Claude Code 2.1.299,
      2026-10-18) the SessionStart hook runs and its `systemMessage` is recorded in the
      transcript (a `hook_success` attachment, exit 0, 55 ms), but the default
      transcript view displays nothing; the CLI shows it as `SessionStart:startup says:
      …`. Desktop's verbose view was not tried. `notice.sh show` records `notice-shown`
      right after printing, whether or not the surface displayed the line, so a day that
      starts in Desktop spends each new notice's once-a-day slot, and a terminal session
      later that day shows nothing. Plan 49 shipped terminal-only and said so in
      `build/CLAUDE.md`, `CLAUDE.md` and spec Decision 8. Work: pick a channel Desktop
      shows (one shape: SessionStart's plain stdout, which reaches Claude as context, so
      the first reply can name the notice) and a way for `show` to tell the surfaces
      apart so it records `notice-shown` only where the line was displayed. Files:
      `build/cc_guide/notice.sh`, `.claude/settings.json`, spec R9 and Decision 8,
      `build/CLAUDE.md`. Size: design. Done when: the owner decides the channel, and a new
      Desktop session shows the notice at its start, or terminal-only is recorded as the
      accepted scope.
      → progress 2026-10-31 (owner ruling): a Desktop channel via SessionStart's plain stdout, which reaches Claude as context in both the CLI and Desktop, so the first reply can name the notice.
      → planned 2026-11-11: specs/plans/89-cc-guide-owner-rulings.md
      → done 2026-11-11 (plan 89): notice.json carries the line as `systemMessage` and as `hookSpecificOutput.additionalContext` with a note asking the first reply to quote it. Live check on Claude Code 2.1.322, 2026-11-11: a new Desktop session's first reply quoted a stand-in notice, and the terminal printed the `SessionStart:startup says:` line and its first reply quoted it too. `show` still records `notice-shown` at print time (F1). The once-a-day half was not observed.
- [x] Observe the once-a-day half of the notice in real sessions (plan 49 Task 10 Step 4,
      skipped: never observed live, and the owner chose to finish as built). Nothing is
      due on `main`, so the real `refresh` leaves an empty notice, and the plan's
      second-session check had nothing to show. The half rests on the offline tests
      (`test_notice_sh.py`, R12.5) and two `show` runs against the real cache. Owner-only:
      write a stand-in notice with `notice.write_notice` and remove `notice-shown` (plan
      49 Task 10 Step 1), start two terminal sessions in this repo on one day, and watch
      that the first shows it and the second shows nothing. Then restore the cache with
      `notice.write_notice(cache, None)`. Size: quick-fix. Done when: the owner has seen
      both sessions and ticks this item with the result.
      → owner-only 2026-11-11: write a stand-in notice, start two terminal sessions in this repo on one day, record that only the first shows it, then restore the cache.
      → done 2026-11-12 (owner): a real notice was due, so no stand-in was written. With `notice-shown` removed, the first terminal session showed the cc-guide notice and the second showed nothing. `notice-shown` then held `2026-11-12` and the digest in `notice.digest` (`04b13cd1…`).
- [ ] `notice.sh` and `notice.py` robustness Minors (plan 49 task reviews and final review;
      left at the completion gate because none needed a fix before merge). In
      `build/cc_guide/notice.sh`: `fail_notice` has no cleanup if a write fails, so it can
      leave a stray `.notice.<pid>.tmp`, and if the `notice.json` move succeeds but the
      digest write fails, `notice.digest` keeps the old digest and the new error stays
      hidden until the next day when the old digest was already shown (and `cksum <
      notice.json` is the one stderr write left unsilenced); two refreshes can both break
      a stale lock and both `mkdir` it (rare); nothing escalates past TERM if a check
      ignores it, and a SIGKILLed refresh leaves its lock for up to 60 minutes; a signal
      landing between the `&` and the `pid=$!` that follows it (the launch window) leaves
      the check running; a signalled run's notice arrives a session late; an unset `HOME`
      makes the cache `/.cache/agent-skills/cc-guide` (tidier: `[ -n "${HOME:-}" ] ||
      exit 0`); a directory at `notice-shown` collects a stray `.notice-shown.<pid>.tmp`
      on every run; `uv run` searches upward for a project (`--no-project` would stop
      it). In `build/cc_guide/cli.py` and `notice.py`: `finished_at` and `ok_epoch` record
      the check's start time (`cli.py`'s `now`), so a long check ages up to the budget
      early; `replace` leaves a `.name.<pid>.tmp` when a write fails; a worktree session
      runs its own `cli.py` against `main`'s data in the shared cache. Size: plan.
      Revisit if: a stray temp file or a lock older than an hour shows up in
      `~/.cache/agent-skills/cc-guide/`, or a failure the notice should have named stays
      silent.
- [x] Test-coverage gaps in the drift notice (plan 49 task reviews; left at the completion
      gate). `check --hook`, in `build/cc_guide/test_cli.py`: no CLI-level test of
      `check()` returning 2 (a `FetchError`); none for `--hook` when `default_cache()`
      fails (nothing is written, by design) or for `hook_failure`'s double `OSError`
      pass; the write-order spy filters on `Path(dst).name`, not on `dst.parent ==
      cache`; the older write-order test keeps a name (`…_leaves_the_notice_then_the_record`)
      that reads only final contents; the setup-error case raises a synthetic
      `SetupError` from a patched `cli.check`. `notice.sh show`, in
      `build/cc_guide/test_notice_sh.py`: nothing pins reading the digest before the
      notice, or the `-f` on `mv`; the empty-notice and no-`HOME` tests would pass on a
      wrong cache path (their siblings guard it); the failed-redirect, no-`HOME` and
      `unfinished`-rename tests run under `/bin/sh` only, not over `SHELLS`. In
      `test_check.py`: the audit-on-failed-fetch test asserts `audit` is present but not
      that `blocks`, `changelog` and `probes` are absent. Size: plan. Done when: each
      gap has a test, or the owner records it as not needed.
      → planned 2026-11-26: specs/plans/109-cc-guide-fetch-notice-and-probes.md
      → done 2026-11-26 (plan 109): the notice's `check --hook`, `check` and `notice.sh` gaps got tests, each pinned by a hand-run mutant (tasks 4 and 5, commits d3a7c5a and 6c6d294).

## 50-superpowers-upstream-fixes — 2026-10-18
- [x] skills/subagent-driven-development/SKILL.md does not say what review-package's exit
      3 means (plan 50 code review, recommendation). Since plan 50, review-package stops
      with exit 3 on an empty or non-descendant BASE..HEAD range: a DONE task with no
      commit, say, or an implementer that committed to the wrong branch. It reports "empty
      commit range" or "HEAD is not a descendant of BASE". The DONE-status and File
      Handoffs text gives the controller no next step for this; upstream documents none
      either. Wording that tells the controller what to do shapes behaviour, so it needs
      writing-skills' micro-test against a no-guidance control. Size: plan. Revisit if: a
      controller mishandles an exit 3, for example by dispatching the reviewer without a
      package or by re-running the same range.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → progress 2026-11-28 (plan 120): X3 control (the text at 8131b81) 5/5 on opus and 5/5 on sonnet; tested and unchanged. Owner: tick at the completion gate?
      → done 2026-11-29 (plan 120): tested and unchanged, X3 control 5/5 on opus and sonnet; owner ticked it at the completion gate (specs/baseline/red-baseline-sdd-text-followups.md).

## 54-entry-check-file-overlaps — 2026-10-18
- [ ] Read `- Rename:`, `- Delete:` and `- Move:` Files lines in `entry_check.py`'s
      overlap report (final review, item 4; owner deferred it, plan 54's D7). The report
      reads only `- Create:`, `- Modify:` and `- Test:` lines (D1). So a path that a live
      plan renames, deletes or moves is not reported: plan 53's line 1610 renames
      `skills/recommend-causal-design/LICENSE` that way. Adding the verbs as-is would
      also count the skill-relative names those lines carry; the same line's `SKILL.md`,
      `README.md` and `references/sources.md` would match the root `README.md`. The work
      needs a rule for skill-relative names first. See
      specs/plans/completed/54-entry-check-file-overlaps.md; touches
      skills/writing-plans/scripts/entry_check.py (`FILES_LINE_RE`, `named_paths`) and
      test_entry_check.py. Size: design. Revisit if: a missed overlap traces to a Rename,
      Delete or Move line.

## audit-3-10-26 routing (no plan; re-verification pass, branch claude/quizzical-hermann-814d89) — 2026-10-18

The repo audit of 2026-10-03 (`specs/completed/audit-3-10-26.md`) was a findings document. `/deferred` and
`deferred_stats.py` read only this file, so the audit's open work was invisible to them, and its
Decision 14, an `<N>-audit-3-10-26` remediation plan, was never written. This section takes that
plan's place. On 2026-10-18 every finding was re-verified against `main@aca0f3d` in eight
read-only verifier passes; the results are in the audit's "Status at 2026-10-18" table. The
items below are the open findings that no existing item or live plan covered, plus three
dispositions of the superpowers drift spec that were never logged (audit B5, the drift record's
unfiled spec candidates and its finding 7). Covered elsewhere, so not repeated: D2,
subagent-driven-development's compaction-recovery rules (the items "Fit the
subagent-driven-development and bayesian-workflow bodies inside the compaction window" and
"Three subagent-driven-development decisions", part 3); B7, the portability spec, and I5, the
causal skill's LICENSE copy (both in plan 53, portability, not executed; two B7 residuals are
below); X3's follow-ups from plan 50's code review of the `find-polluter.sh` and
`review-package` fixes (section `50-superpowers-upstream-fixes`); and the rest of B3, two triage
items that gave silent wrong outputs (sections 33 and 34). Every item was found on 2026-10-03
unless it says otherwise, not on this section's date, and names its audit ID; anchors are
re-taken at `aca0f3d`. Routes follow the audit's: its "direct fix" is Size quick-fix, its "spec"
is Size design, a watch item has a Revisit if, and an owner call opens the Done when. Items run
in theme order: superpowers drift; the model lifecycle (tune, track and the comparator);
bayesian-workflow; producers and routing; script bugs; process; docs; licensing and
repository hygiene. After this pass, PR #61 added the test-suite registry plan, which PR #62
renumbered to plan 55 (`specs/plans/completed/55-test-suite-registry.md`). Plan 55 ran on
2026-10-18. It replaced CLAUDE.md's per-suite commands (lines 66–125) and cut the file from 199
lines to 146 (197 after plan 52's merge). It then re-anchored the items below that cited
CLAUDE.md lines or its 199-line limit: D8 (the snippet-tier wording), D9 (the "Single test"
example), D10 (the Mancuso credit), F9 (the snippet pin bump) and B11 (the floating snippet
tier). D9's pointer to `CLAUDE.md:66-68` now names the registry's notes for the `build` suite.

- [x] Decide whether classification-codes bundles Census industry (IND) codes (audit-3-10-26 F5
      and its Decision 10, found 2026-10-03; re-verified 2026-10-18: `data/` holds
      `census_occ_*` files only, and no spec scopes IND out). CPS has used the 2022 Census
      industry classification since January 2025 (`skills/bls-data-context/references/cps.md:309`),
      and Census publishes the 2017 and 2022 industry code lists with crosswalks
      (<https://www.census.gov/topics/employment/industry-occupation/guidance/code-lists.html>).
      Bundle path, a plan: mirror the OCC pattern in `skills/classification-codes/scripts/build.py`
      (`parse_census_occ` `:599`, `validate_census_occ` `:651`, `expand_census_occ` `:664`,
      build entries `:812-841`) with `census_ind_2017`, `census_ind_2022` and a NAICS
      expansion, and update the file table (`SKILL.md:41-56`) and recipes; adding "IND" to the
      description needs writing-skills' micro-test. Out-of-scope path, a quick fix: one body
      sentence at the boundary section (`SKILL.md:228-234`) pointing at the Census page.
      Size: design. Done when: the owner picks a path and it lands.
      → progress 2026-11-17 (owner ruling): bundle path. Mirror the OCC pattern in `scripts/build.py` with `census_ind_2017`, `census_ind_2022` and a NAICS expansion, and update the file table and recipes (a plan, and the description change needs a micro-test).
      → planned 2026-11-26: specs/plans/111-codes-and-bls-reference-skills.md
      → done 2026-11-26 (plan 111)
- [ ] Watch for the NAICS 2027 and SOC 2028 publications that would require a classification-codes
      rebuild (audit-3-10-26 F12, routed "watch" and never filed; found 2026-10-03). The data
      bundles NAICS 2022 and SOC 2018 only. Triggers: OMB's final NAICS 2027 notice; the Census
      2027 structure and 2022→2027 concordance workbooks; the SOC 2028 second Federal Register
      notice (still "TBD" on bls.gov/soc/2028 when the audit read it,
      `revision-process.md:154`). A rebuild should land the count test from the H3 item in this
      section first. Size: plan. Revisit if: any of those three publications appears.
- [x] Add tests for the classification-codes and geographic-codes builds (audit-3-10-26 H3, found
      2026-10-03; re-verified 2026-10-18, all three parts open). (a) Three validators have no
      test: `validate_naics_concordance` (`skills/classification-codes/scripts/build.py:380`),
      `validate_soc_crosswalk` (`:581`) and `validate_census_occ` (`:651`); write RED-first
      tests for their row-count bands, duplicates and SOC levels. (b) No test covers an offline
      fetch: classification-codes' fetch tests (`test_build.py:661`, `:668`) never pass
      `offline=True`, so the missing-cache error at `build.py:110-111` is untested, and
      geographic-codes' `fetch` (`skills/geographic-codes/scripts/build.py:183-206`) has no test;
      `read_sheet` (`:209`) is tested only indirectly. (c) Nothing ties the counts in the
      SKILL.md file tables (classification-codes `SKILL.md:45-56`, "2,125 (1,012 six-digit)";
      geographic-codes `SKILL.md:44-51`, "3,222 current plus 21 closed") to `data/` or
      `MANIFEST.md`; they match today. Plan 53 (portability, not executed) edits both skills'
      "Rebuilding the data" blocks and adds PEP 723 headers to both `build.py` files, so
      sequence this around it. Size: plan. Done when: the tests in (a)–(c) exist and pass, and
      (c) fails when a count drifts.
      → progress 2026-11-15 (skill restore): plan 53 ran and retired on 2026-10-20, before the
      archive, so there is nothing left to sequence around. The line anchors above still hold
      on 2026-11-15.
      → planned 2026-11-26: specs/plans/111-codes-and-bls-reference-skills.md
      → done 2026-11-26 (plan 111)
- [x] Clean up bls-data-context's OEWS reference and research residue (audit-3-10-26 B4,
      found 2026-10-03; parts (8) to (10) of the audit_1_3_26 P2-tier item in this section).
      The three parts left that item when the skill was archived on 2026-10-27, before the
      owner picked its keepers on 2026-10-31, so no ruling covers them. The skill came back
      from `archive/skills/` on 2026-11-15. (8) `skills/bls-data-context/references/oews.md`
      is still a downloader build-spec ("Build a repeatable downloader…" `:5`; "## 12.
      Acceptance criteria" `:458`) with no panel, vintage or series-ID anatomy. (9)
      Research-session residue: `qcew.md:5` ("Primary pages provided by the user:"),
      `cps.md:547` (an unused `[CENSUS-TP66-USER-URL]` tag) and `oews.md:45` (first person).
      (10) LAUS is a description trigger (`SKILL.md:9`) with no selector row (`:36-48`).
      A change to the description needs writing-skills' micro-test. Size: plan. Done when:
      the owner has picked the keepers, they are fixed, and the rest are recorded here as
      dropped.
      → progress 2026-11-17 (owner ruling): keepers are (8), (9) and (10), all three. (8) Rewrite `references/oews.md` from a downloader build-spec into a reference with panel, vintage and series-ID anatomy. (9) Remove the research-session residue at `qcew.md:5`, `cps.md:547` and `oews.md:45`. (10) LAUS gets a selector row in `SKILL.md`, or leaves the description (a description change needs a micro-test).
      → planned 2026-11-26: specs/plans/111-codes-and-bls-reference-skills.md
      → done 2026-11-26 (plan 111)
- [x] Run `/fix-issue` live once, end to end (audit-3-10-26 B12, found 2026-10-03). The
      agents-and-commands spec deferred its live check "to first real use"
      (`specs/completed/agents-and-commands-expansion.md:233-234`), and plan 17 recorded it in
      its header only (`specs/plans/completed/17-agents-and-commands-expansion.md:13-16`),
      where `/deferred` never looks, and no backlog item recorded it before this one. Needs an
      interactive session on a real bug issue, so it is the owner's. Take the D4 item in this
      section first, so the run tests the final flow. Size: quick-fix. Done when: a real issue
      goes through `/fix-issue` and the resulting PR links it, with the run recorded here.
      → owner-only 2026-11-11: run `/fix-issue` on a real bug issue in an interactive session, and record the run and its PR here.
      → done 2026-11-12 (owner): `/fix-issue 180` ran in an interactive CLI session (Claude Code 2.1.322) on lowmason/agent-skills#180, a 0-d `groups` that raised the wrong error in `skills/tune-hyperparameters/scripts/time_series_cv.py`. The run took the worktree, test-driven-development and verification-before-completion steps, then finished through finishing-a-development-branch. Its PR, lowmason/agent-skills#182 (`Fixes #180`), merged as `8427b72` and closed the issue.
- [ ] Watch the `sbc_rank` recipe, which no gate runs (audit-3-10-26 B10, found 2026-10-03;
      first noted on 2026-09-03 in a closure note in section
      `20-bayesian-workflow-book-integration`: "Standing gap, not closed"). The sketch in
      `skills/bayesian-workflow/references/model-criticism.md:159` is fenced `python norun
      slow`, so no snippet tier executes it, and its recorded first fix was itself wrong (a
      scalar site indexed the draw axis). Size: quick-fix. Revisit if: the sketch is edited, a
      slow snippet tier is added, or a user reports SBC ranks bunched at 0 and L.
- [x] Owner picks the keepers from audit_1_3_26's never-logged P2 tier; one text batch then
      fixes them (audit-3-10-26 B4 and its Decision 3, found 2026-10-03; the tier dates from
      audit_1_3_26, 2026-07-03, and plan 4 deferred it "to a future plan" that was never
      written, `specs/plans/completed/4-audit_1_3_26.md:19`). Re-verified 2026-10-18: no
      cited line has changed, and no keeper decision is recorded. Still open: (1)
      receiving-code-review quotes "your human partner's rule" at
      `skills/receiving-code-review/SKILL.md:90` and `:102` ("You and reviewer both report to
      me"); restate or drop those two quotes only, since "your human partner" is now house
      wording elsewhere. (2) Its `:34` cites an instruction-file ban that no instruction file
      contains. (3) test-driven-development has no pointer to develop-testing-strategy (its
      When to Use, `:16-29`; the reverse pointer exists). (4) recommend-probabilistic-model
      keeps retired-spec labels: "Which book (C3)" (`SKILL.md:60`); "the C2 finding",
      "(C3)" and "verify (C1)" (`references/drill-down.md:15`, `:38`, `:48`); "(C5)"
      (`references/pyprobml-index.md:4`); C4 stays only with its inline definition
      (`SKILL.md:65`). (5) writing-skills' naming examples name skills that do not exist here
      (`skills/writing-skills/SKILL.md:73`, `:287-288`, `:292`). (6) bayesian-workflow
      installs with bare `pip install` lines (`SKILL.md:48-57`, `:113`, `:120`, and its README
      and two references); the owner decides whether they stay as an environment recipe or
      become `uv`. (7) validate-data still says "For PyMC: pass `random_seed`"
      (`SKILL.md:144`, `:148-149`). (8)
      systematic-debugging points at a nonexistent "Phase 4.5" (`SKILL.md:237`; the target is
      Phase 4, step 5). (9) Narrative blocks that upstream has removed:
      `skills/verification-before-completion/SKILL.md:112-119` ("If you lie, you'll be
      replaced.") and `skills/dispatching-parallel-agents/SKILL.md:188-195` (upstream keeps
      that skill's "Real Example from Session", `:146-171`). (10) explore-data says its
      `--json` output is "a machine-readable version of all three" outputs that rpm
      consumes "directly" (`SKILL.md:240-245`), but the JSON omits the numeric summary and the
      top categoricals (`scripts/profile.py:341-347`), and rpm's `characterize.py` takes only
      a data path. (11) Cross-skill wiring: design-architecture links to neither brainstorming
      nor writing-plans; brainstorming never names creative-thinking (its propose-approaches
      step, `:33`, `:81-83`); tech-debt names neither develop-testing-strategy nor
      validate-data (`SKILL.md:136`, `:103`). The same "your human partner's" wording,
      outside B4's list: `skills/test-driven-development/testing-anti-patterns.md:37` and
      `:247`, and a heading at `skills/systematic-debugging/SKILL.md:239`. B4's tech-debt
      sub-item is in the G15 item in this section. Sequence after plan 53 (it
      edits writing-skills, bayesian-workflow, explore-data, rpm and NOTICE, and requires a
      writing-skills RED baseline first) and with the superpowers-drift work, which edits the
      same ported skills. Edits to the discipline skills (receiving-code-review,
      test-driven-development, writing-skills, systematic-debugging,
      verification-before-completion) need micro-tests, unless the owner accepts upstream's
      removal as the evidence for the two narrative deletions; each change to a ported skill
      gets a NOTICE change-list line. Size: plan. Done when: the owner has picked the keepers,
      they are fixed, and the rest are recorded here as dropped.
      → progress 2026-10-31 (owner ruling): keepers are (1), (2), (3), (4), (6) with the pip lines becoming uv, (8), (9) with upstream's removal standing in for a micro-test, (10) and (11). Drop (5) and (7) → dropped: (5) the naming examples show a pattern and do not claim that the skills exist here. (7) the PyMC seed advice is correct for PyMC users.
      → planned 2026-11-05: specs/plans/77-audit-p2-text-fixes.md
      → done 2026-11-06 (plan 77): keepers (1), (2), (3), (4), (6), (8), (9), (10) and (11) landed; see specs/plans/completed/77-audit-p2-text-fixes.md. The micro-test for (3) missed its bar, the owner kept the pointer, and the final review then scoped its last sentence to new behavior. Three review leftovers are filed → item: 77-audit-p2-text-fixes — 2026-11-06
      → dropped: the three unpicked "your human partner's" lines (`skills/test-driven-development/testing-anti-patterns.md:37` and `:247`, and the heading at `skills/systematic-debugging/SKILL.md:244`) show sample remarks a partner might make, not rules attributed to the owner (owner, plan 77 review, 2026-11-05).
- [x] Check the skill listing after the four 2026-10-04 skill merges (audit-3-10-26 I7, found
      2026-10-03). No `/context` or `/doctor` reading has been recorded since the JAX and
      causal-design merges; the last is 2026-07-30 (30 skills, in section
      `19-methodology-pipeline-skills`). Descriptions now total 21,505 characters over 37
      skills, 22,194 with names (19,793 over 32 at the audit). This session's own listing
      (Opus 5.5, desktop app, 2026-10-18) named all 37, which is weak evidence that nothing
      is dropped. Run `/context` and `/doctor` once on the execution model and record the
      reading here. If a description is dropped, use `skillOverrides` or prune plugins; do
      not trim descriptions. The open plan-35 items `listing-aggregate` and guide note S-109
      cover the lint, not this reading. Size: quick-fix. Done when: the reading is recorded.
      → owner-only 2026-11-11: run `/context` and `/doctor` once in an interactive session on the execution model, and record the reading here.
      → done 2026-11-12 (owner): on Claude Code 2.1.322 in the CLI with Sonnet 5.5 (the session log shows both), `/context` listed 103 skills at 19.6k tokens, and `/doctor` reported every personal skill's description in the listing. The one personal skill absent from it is dispatching-parallel-agents, by design (`disable-model-invocation: true`).

## 52-write-with-asd-ste100 — 2026-10-18
- [ ] Agent mode for this repo's own agent-to-agent text: subagent dispatches, task briefs
      and handoff briefs (the spec's Out of scope). Deferred because the spec's Decision 1
      keeps every other skill unchanged. It would take a design pass over
      subagent-driven-development, prepare-handoff and the agent prompts, using
      `skills/write-with-asd-ste100/references/agent-mode.md`. Size: design. Revisit if: the
      owner wants agent mode in the repo's own dispatches.
- [ ] An always-on rule for Codex and Gemini (the spec's Out of scope, Decision 7). Codex
      and Gemini installs get the skill without the rule. It would take each runtime's own
      always-on mechanism and an `install.py` path for it. Size: design. Revisit if: the
      owner uses Codex or Gemini for writing work.
- [ ] A lint check for bare labels (the spec's Out of scope). Deferred because a regex
      cannot tell "O6" from "S3", "EC2" or "Q4". Size: design. Revisit if: a rule can
      separate labels from product and period names.
- [ ] prithivrajmu's HTML and video guides (the spec's Out of scope, Decision 4). Size:
      plan. Revisit if: the owner asks for HTML pages or explainer videos.
- [ ] Restyling the repo's existing documents (the spec's Out of scope, Decision 3). The
      rule changes existing text only when the user asks. Size: plan. Revisit if: the owner
      asks for a restyle of named documents.
- [x] `SKILL.md` has no line that keeps the strength of an obligation word such as "should"
      (the `skill-r2` reading). In that re-run, 3 of the 5 `agent-instruction` replies
      turned "should" into a bare command or "must". The case's pre-registered checks cover
      the conditions and the "sometimes" hedge, not "should", so all five runs passed. The
      rule "Keep modality" sits only in
      `skills/write-with-asd-ste100/references/agent-mode.md`, and the no-tool agent cases
      read `SKILL.md` alone (section 8 of `specs/completed/write-with-asd-ste100-test-record.md`). It
      would take one line in `SKILL.md`'s meaning rules, a pre-registered check for
      obligation words in the kit's `cases.py`, and a re-run of the three agent cases. A
      wording change to measured text needs the owner's go-ahead. Size: plan. Done when: a
      pre-registered check covers obligation words and the three agent cases pass it at 4 of
      5 or more.
      → progress 2026-11-17 (owner ruling): go ahead. Add one line to `SKILL.md`'s meaning rules and a pre-registered obligation-word check to the kit's `cases.py`, then re-run the three agent cases.
      → planned 2026-11-27: specs/plans/114-ste-drift-and-obligation-word.md
      → done 2026-11-27 (plan 114): `SKILL.md`'s meaning rules gain the **Obligation** line (commit `546181a`). The pre-registered obligation check passes at 5 of 5 in every treatment cell on Opus 5.5 and Sonnet 5.5; the control's Sonnet `agent-instruction` passed it at 1 of 5. The registered all-checks bar was missed on treatment `agent-instruction` Sonnet (2 of 5, a guessed actor and a sentence cap), and the owner accepted that under this item's done-when (plan 114 D9). Record: `specs/baseline/red-baseline-ste-obligation-word.md`. The actor-guess fault is filed → item: 114-ste-drift-and-obligation-word — 2026-11-27
- [ ] Three review fixes have no test that would catch a regression (final review). They are
      the `python3` call in `references/agent-mode.md`, the kept "should" in
      `references/examples.md`, and the symbolic-link check in
      `references/document-rewrite.md`, step 3. The re-run cases cannot open those files,
      and the document cases use plain files, so no run reached the link branch. It would
      take a document case in the kit's `cases.py` that names a tracked symbolic link, and a
      run of the document cases. Size: plan. Revisit if: the skill's cases run again for any
      reason, and add the case then.
      → planned 2026-11-27: specs/plans/114-ste-drift-and-obligation-word.md
      → progress 2026-11-27 (plan 114): the kit gained `doc-symlink` (a tracked link to a tracked target with uncommitted edits), and all four document cases ran on Opus 5.5 and Sonnet 5.5. `doc-symlink` passes its registered end-state checks (Opus 5/5, Sonnet 4/5), but 7 of its 14 reps wrote through the link into the dirty target first, so the owner left the symbolic-link part open (D11) and the step 3 wording is filed → item: 114-ste-drift-and-obligation-word — 2026-11-27. The `python3` call in `references/agent-mode.md` and the kept "should" in `references/examples.md` stay unreached: every agent rep opened `agent-mode.md` but had no shell, and no rep opened `examples.md`.
- [x] The next drift review of both upstreams. Compare from the pins in NOTICE. The review of
      2026-10-31 read danyuchn/asd-ste100-skill through `255631a3` and prithivrajmu/asd-ste100
      through `058c1f58`. Size: quick-fix. Revisit if: a compare from `255631a3` (danyuchn) or
      `058c1f58` (prithivrajmu) to HEAD changes the linter, a rule-set file (SKILL.md or
      references/) or a LICENSE.
      → triggered 2026-11-11: a GitHub compare from `255631a3` to HEAD shows 31 danyuchn commits that change `scripts/ste-lint.py` and `README.md`. The prithivrajmu compare from `058c1f58` changes only `.github/workflows/`.
      → done 2026-11-12 (/deferred quick fix): danyuchn's 31 commits through `a4905d92` change only `scripts/ste-lint.py` and `README.md`. No rule-set file or LICENSE changed since `3944283c`, and the linter's `RULES` table is byte-identical. prithivrajmu's 4 commits through `cf9787b6` are Dependabot bumps in `.github/workflows/`. The linter now lints a front-matter `description` as prose, protects more modal hedges (`cannot`, `can't`, `won't`, `shan't`, `very`, `well`) and reads Markdown as GitHub does. The owner chose to re-vendor under that contract: b9fe65a makes `scripts/ste-lint.py` byte-identical to `a4905d92` (mode kept 100644). `test_ste_lint.py` pins the new bytes, tests that only the description is linted, and tests the wider hedge guard. The self-test passes under 3.13 and `/usr/bin/python3` 3.9.6. `NOTICE` and both sources files credit pull requests #43, #47 to #51, #53, #54, #56 and #61 to #63, and the list-marker and heading fixes committed upstream under the name "t", with no linked GitHub account. The next review is a watch item. → item: 52-write-with-asd-ste100 — 2026-10-18
- [x] The next drift review of both upstreams. Compare from the pins in NOTICE. The review of
      2026-11-12 read danyuchn/asd-ste100-skill through `a4905d92` and prithivrajmu/asd-ste100
      through `cf9787b6`. Size: quick-fix. Revisit if: a compare from `a4905d92` (danyuchn) or
      `cf9787b6` (prithivrajmu) to HEAD changes the linter, a rule-set file (SKILL.md or
      references/) or a LICENSE.
      → triggered 2026-11-14: a GitHub compare from `a4905d92` to danyuchn's `master` shows 1 commit, `d5caf549` (2026-11-12, a sentence-end fix for trailing emphasis marks), which changes `scripts/ste-lint.py` (+558/−27). The prithivrajmu compare from `cf9787b6` shows no commit.
      → done 2026-11-14 (/deferred quick fix): danyuchn's 2 commits through `9c351694` are `d5caf549` (pull request #66 by Yuri Perin, `yupasik`: a trailing `*` or `_` after a stop ends a sentence only when emphasis uses it, so `file.*` no longer splits one) and `9c351694` (#70: upstream SKILL.md moves `version` under `metadata`, a key our SKILL.md does not have). `RULES`, `_front_matter` and `_scalar_pieces` are unchanged, so items [133] and [134] stay open, and no LICENSE changed. prithivrajmu has no commit after `cf9787b6`. The owner chose to re-vendor: `scripts/ste-lint.py` is now byte-identical to `9c351694` (blob `233590dc`, mode kept 100644). `test_ste_lint.py` pins the new bytes and tests that `file.*` does not end a sentence (failed first on the `a4905d92` copy) and that a bold closer still does. The suite passes (11 passed), the self-test included, under 3.13 and `/usr/bin/python3` 3.9.6. `NOTICE` and both sources files move the pin and credit #66, and `check_provenance.py` passes. → item: deferred-quick-fixes-2026-11-14 (no plan; /deferred quick fixes, branch claude/deferred-quick-fixes-3a035d) — 2026-11-14

## 55-test-suite-registry — 2026-10-18
- [ ] Run the registered suites in CI (the spec's Out of scope).
      `.github/workflows/lints.yml` runs the commit lints on PRs and `main`. Two of those
      lints run a pytest selection, but no registered suite runs in full. Today
      `run_suites.py --all` runs them by hand. CI would need node, a 3.9 `/usr/bin/python3`
      and `build/.scratch/`. See specs/completed/test-suite-registry.md. Size: design.
      Revisit if: the owner wants suites in CI.
- [ ] Add parallel runs, per-suite timeouts and machine-readable output to
      `build/run_suites.py` (the spec's Out of scope). Today `--all` runs the suites one
      after the other, with no time limit, and prints text only. See
      specs/completed/test-suite-registry.md. Size: plan. Revisit if: `--all` gets slow or a
      tool needs to parse its results.
- [ ] Move the lint, snippet, JAX, smoke, rebuild and citation commands into the runner (the
      spec's Out of scope). Plan 55 moved only the commands for the directory-scoped pytest
      suites out of the root `CLAUDE.md`. The other commands stay in its Commands block. See
      specs/completed/test-suite-registry.md. Size: design. Revisit if: `CLAUDE.md` nears
      its 200-line limit again.
- [x] Share the git helpers that `build/run_suites.py`, `build/check_conformance.py` and
      `install.py` each carry as a separate copy (final review of plan 55). The owner ruled
      that the copy stands, because the plan mandated it. `git_env()` removes git's
      repo-local variables from the environment. It and the `git ls-files --cached --others
      --exclude-standard -z` listing now exist three times. Plan 55 copied them into the
      runner on purpose. `check_conformance.py` imports pyyaml, and the runner must stay
      stdlib-only. The fix is one stdlib-only module in `build/`. `check_conformance.py` and
      `run_suites.py` would import it. `install.py` can stay standalone. Size: plan. Revisit
      if: a fourth copy appears, or `check_conformance.py` changes its git helpers.
      → triggered 2026-10-31: plan 66 (Task 9) added a fourth copy of the `git ls-files --cached --others --exclude-standard -z` listing at `build/versions_check.py:47`. The item for that copy is in section `66-package-versions — 2026-10-27`.
      → planned 2026-11-26: specs/plans/110-build-runner-and-ci-kit-suites.md
      → done 2026-11-26 (plan 110): `build/git_listing.py` holds `git_env`, `git_reason` and the kept-files listing; `run_suites.py`, `check_conformance.py` and `versions_check.py` import it, and `install.py` keeps its own copy.
- [x] Harden `build/run_suites.py` (final review of plan 55, Minors). No defect shows in the
      tree today. (a) `--check` counts any test file under a registered suite directory.
      Pytest's default `norecursedirs` skips some directory names while it recurses: `.*`,
      `build`, `dist`, `node_modules`, `venv`, `*.egg`, `_darcs`, `CVS` and `{arch}`. A file
      such as `skills/x/scripts/build/test_y.py` would pass the check and never run. On
      2026-10-18, none of the 50 test files in the tree was hidden this way. Skip those
      names in `pytest_dirs()`, or state the limit in the docstring. (b) `validate()`
      accepts a `with`, `extras` or `pythons` value that starts with `-`. uv would read it
      as an option. Refuse it, and keep the shell form character for character, so do not
      use `--with=dep`. (c) `run_suites.py alpha --extras beta` exits 2 with "unrecognized
      arguments", because an option may not sit between suite names. `parse_intermixed_args`
      may fix this. (d) The fail-closed message drops git's own stderr. (e) Exit codes are
      bare literals (clean-code rule G25: use a named constant). `list_suites()` and
      `main()` have no docstrings. The `[...][:1]` idiom, which reports only the first
      out-of-order pair, is unexplained. (f) The module docstring says "From any directory
      in the repo" beside root-relative paths. Size: plan. Done when: each part is fixed or
      declined in writing.
      → planned 2026-11-26: specs/plans/110-build-runner-and-ci-kit-suites.md
      → done 2026-11-26 (plan 110): parts (a) to (f) are fixed (commit 2ebb308 and its survivor tests); (a) is a new `--check` finding matched only below the containing suite's `dir`.
- [x] Close the test gaps in `build/test_run_suites.py` (task reviews and final review of
      plan 55). A mutation check on 2026-10-18 deleted the `is_file()` guard, which skips
      tracked files that were removed from the working tree. All 51 tests stayed green.
      Deleting `--cached` is caught by `test_the_real_registry_passes_check`. These cases
      also have no test: the `validate()` branches for a non-list `suite`, a non-table
      entry, an absolute `dir`, a non-string `name` or `dir`, and wrong element types in
      `extras` or `pythons`. Notes that print before the run and after the first header
      (`FakeRuns` prints nothing, so two mutations stay green). `--list` with `--extras`,
      with `--` arguments and with no names. `run_subprocess()` on success: the cwd, the
      return code and the environment passthrough. A registry with malformed TOML. The tests
      also depend on the environment in two places.
      `test_check_fails_closed_outside_a_git_repository` assumes that pytest's `tmp_path`
      lies outside any git work tree, so set `GIT_CEILING_DIRECTORIES`. The `--check`
      fixtures read the user's global git excludes, so set `GIT_CONFIG_GLOBAL=/dev/null` and
      `GIT_CONFIG_NOSYSTEM=1`, as `clean_env` in `build/test_commit_lints.py` does. Last,
      `test_unregistered_suite_is_refused` plants its file in `skills/tech-debt/scripts`. It
      breaks loudly if that directory ever gets a registered suite, so add a precondition
      assert. New tests move the plan's test counts, so write a small plan first. Size:
      plan. Done when: each gap has a test or is declined in writing.
      → planned 2026-11-26: specs/plans/110-build-runner-and-ci-kit-suites.md
      → done 2026-11-26 (plan 110): 14 new tests plus the `tools/scan` precondition in `test_unregistered_suite_is_refused` (554e60b); commit 22f342a also keeps the default git excludes file out of the fixtures.

## 56-diagnostics-harness-verdicts — 2026-10-19

From the final review of plan 56 (the code-reviewer and Codex seats at `6043d59`, then the fix wave
`4d53a78`). The owner chose which findings to fix. These are the rest. Line anchors are at
`6043d59`.

- [x] A run with R-hat flags and an unchecked sampler check never names the unchecked check
      (final-review item G4, 2026-10-19). Plan 56's "Not checked:" step comes only from
      `_closing_steps` in `skills/bayesian-workflow/scripts/check_diagnostics.py`, which runs when
      no other step exists, and the fair or poor convergence line omits it as well. Decision D2
      words the rule as "the all-clear names it", so the build matches D2. Deferred as a design
      call: should a partial-run report also say what did not run? Size: design. Done when: the
      owner decides, and either every run's steps and summary name the unchecked checks, or the
      decision to keep D2's wording is recorded here.
      → progress 2026-10-31 (owner ruling): name them in every run. Every run's steps and summary name the unchecked checks (tree depth, E-BFMI, divergences), not only the all-clear.
      → done 2026-11-02 (/deferred quick fix): every run with a step now gets a "Not checked:" step
      for the sampler checks, and the good, fair and poor summaries name them. Tests pin both.
- [ ] The writer's verdict and the reader's rating can disagree in the reverse direction
      (final-review Minor, 2026-10-19). Plan 56's DF12 covers only a writer that says "ready" while
      the reader blocks. The reverse needs `all_ok` false with no flagged block: `_rate_convergence`
      in `skills/bayesian-workflow/scripts/check_diagnostics.py` then rates "good", which passes the
      all-clear gate, while the writer says "Convergence issues detected". The "good" summary also
      omits unchecked sampler checks. Real output can barely reach this case. Fix: rate by blocks
      when `all_ok` is false but no block flags, or have the writer record which check failed. Size:
      design. Revisit if: a real `diagnostics.json` shows `all_ok` false with every block ok.

## 57-document-python-package — 2026-10-19
- [ ] A new spike for great-docs 0.18 (the spec's Out of scope: the post-migration `docs/`
      layout). The skill stops on any version outside `>=0.17.0,<0.18` and on a `docs` or `both`
      layout. Widening the range takes a new spike against the new release, a new range in
      `skills/document-python-package/scripts/preflight.py` (`LOWEST`, `FIRST_EXCLUDED`, `RANGE`)
      and in SKILL.md, and a check of the five official skills at the new tag. Size: plan.
      Revisit if: PyPI publishes great-docs 0.18.0 or later.
- [ ] Internal hosts and package indexes (the spec's D1 and Out of scope). The skill covers
      github.com, PyPI and GitHub Pages only. Size: design. Revisit if: the owner documents a
      package that is not public.
- [ ] A gate check for stale frozen examples (plan 57's D11). great-docs 0.17.0 freezes every
      executed page by default (`Freeze mode: auto`), docstring examples included. After a change
      to a function's body with its docstring unchanged, `uv run great-docs build` exits 0 and the
      page shows the stale frozen output, so the gate's build check passes a broken example. A
      committed `_freeze/` cache, which SKILL.md advises for slow pages, also holds the
      docstring-example output (the spike's S4), so CI reuses it too. A fix might build with
      `freeze: false` in `great-docs.yml` inside the gate, or check the examples another way.
      Evidence: the spike record's S3 and S4 (`specs/verification/57-great-docs-0.17.0.md`).
      Size: design. Revisit if: an agent or a user ships a docstring example that no longer runs,
      or the owner wants the gate to prove that every example runs.
- [ ] Packages whose `requires-python` allows Python below 3.11 (plan 57's D12). great-docs
      0.17.0 needs Python 3.11 or later, so the pin fails `uv lock` for them, and the skill now
      stops. Support could mark both pins with `; python_version >= '3.11'` (the D6 reviewer's
      probe resolved a `>=3.9` package that way) and run the docs commands on a 3.11+
      interpreter. The local `uv run` path on an older interpreter is untested. Size: plan.
      Revisit if: the owner documents a public package that still supports Python 3.10 or older.
- [ ] A uv workspace member (plan 57's D6 review). `preflight.py` reads `uv.lock` only from the
      folder it runs in. In a uv workspace the lock sits at the workspace root, so a member
      package stays at `next: pin` after it is pinned and locked. The spec does not cover
      workspaces. Size: plan. Revisit if: the owner documents a package that is a member of a uv
      workspace.
- [ ] Curating the package's published `SKILL.md` (the spec's D5 and Out of scope). Great Docs
      publishes one by default, and this skill keeps that default with no review step. Size:
      design. Revisit if: the owner wants to review or edit the generated skill.
- [ ] Gate check 3 lints more than the Docstrings section asks for (plan 57's final review,
      Important; the owner chose to defer it). `uv run numpydoc lint $(git ls-files --cached
      --others --exclude-standard '<package-dir>/*.py')` checks every module, class and function
      node in the package folder, and the `exclude` regex `\._\w+$` matches only private names. A
      probe with numpydoc 1.11.0 and the skill's table gave `GL08` on a nested function inside a
      documented public function, on a public function in a private module (`_internal.helper`),
      and on an in-package test module and its test function. SKILL.md's Docstrings section asks
      only for the `__all__` exports and the public methods of exported classes. So on a typical
      package, check 3 fails on names that the skill never mentions, and the agent may widen
      `exclude` on its own. The check fails closed. Options: one Docstrings sentence that names
      what check 3 covers, an `exclude_files` pattern for in-package tests, or a rule for what the
      agent may add to `exclude`. Each changes SKILL.md (plan 57's D7), so it needs a GREEN re-run
      or a record of the text that GREEN did not measure. Size: design. Revisit if: an agent or a
      user hits check 3 on a nested function, a private module or an in-package test in a real
      package.

## 51-claude-code-drift-automation — 2026-10-19
- [x] Write `latest/` as a whole, not page by page (plan 51 final review, Minor; the owner chose to
      log it). `live_docs` in `build/cc_guide/check.py` writes each page in place, then
      `changelog.md` and `llms.txt`, then `fetch.json` last. `rebaseline --head` trusts the head in
      `fetch.json` to name the pages beside it, so it refuses once a fetch has finished at another
      head. It cannot see a fetch in progress, or one that died mid-write (a full disk, or a kill
      from the refresh trap): then some pages hold the newer text while `fetch.json` still names
      the older head, until the next check. In that time a triage's `rebaseline --head <older
      head>` passes the pin and can hash a newer page. Verify and audit packets stay protected,
      because `copy_to_snapshot` in `build/cc_guide/state.py` refuses bytes that differ from the
      packet's snapshot. `test_a_new_head_is_recorded_only_after_every_page_is_written` in
      `build/cc_guide/test_check.py` builds this state. Fix: `live_docs` writes `latest/` into a
      staged directory and swaps it in at once, as `notice.py` swaps its files with `os.replace`.
      That is spec-level (Layout, R6.3, R6.4) and goes beyond plan 51's D1. See
      `specs/plans/completed/51-claude-code-drift-automation.md`, "O3". Size: design. Done when: a
      check that fails partway leaves `latest/` as it was, a test in `build/cc_guide/test_check.py`
      pins it, and the spec's R6.3 and R6.4 state the whole-directory swap.
      → progress 2026-11-17 (owner ruling): approve the staged swap. `live_docs` writes `latest/` into a staged folder and swaps it in at once, a test in `build/cc_guide/test_check.py` pins it, and the spec's R6.3 and R6.4 change to match.
      → planned 2026-11-26: specs/plans/109-cc-guide-fetch-notice-and-probes.md
      → done 2026-11-26 (plan 109): each fetch now builds its own generation folder and `latest` swaps to it with one rename; readers pin one generation (tasks 1 and 2, the final-review fix ef52e5a, spec amended in ff952aa).

## 53-agent-skills-portability — 2026-10-20
- [x] Trigger-eval suites (plan 53's spec, Out of scope): about 20 labeled queries per skill,
      near-miss negatives and a train/validation split, starting with the overlapping
      data-and-modeling skills. Deferred because they are expensive and need isolated
      sessions. They are also the prerequisite for any future description rewrite. See
      `specs/completed/agent-skills-portability-spec.md`, "Out of scope". Size: design. Done
      when: the overlapping data-and-modeling skills have a trigger-eval suite with labeled
      queries, near-miss negatives and a train/validation split.
      → planned 2026-11-28: specs/plans/118-portability-lints-and-skill-checks.md
      → done 2026-11-28 (plan 118): the data-and-modeling suite and kit in `specs/baseline/trigger-evals-data-modeling/` (160 queries, seeded 14/6 split) and its 320-rep baseline in `specs/baseline/trigger-evals-data-modeling.md`.
- [ ] Distribution channels (plan 53's spec, Out of scope): a Claude Code `marketplace.json`,
      `npx skills`, `gh skill`, or a Codex plugin. Deferred because these are outward-facing,
      and plugin namespacing (`/plugin:skill`) conflicts with the bare-name cross-reference
      invariant (CLAUDE.md, "Provenance is load-bearing"). See
      `specs/completed/agent-skills-portability-spec.md`, "Out of scope". Size: design.
      Revisit if: the owner decides to publish the skills through one of these channels.
- [x] Codex adapters for `/deferred`, `/fix-issue` and `/license-audit` (plan 53's spec, Out
      of scope), as manual-only skills with `agents/openai.yaml`. The commands are
      `commands/deferred.md`, `commands/fix-issue.md` and `commands/license-audit.md`; Codex
      has no command adapter here (CLAUDE.md, "Runtime adapters"). R1.6 is the groundwork:
      `build/check_frontmatter.py` now requires `policy.allow_implicit_invocation: false` in
      `agents/openai.yaml` beside `disable-model-invocation: true`. See
      `specs/completed/agent-skills-portability-spec.md`, "Out of scope". Size: plan. Done
      when: each of the three commands has a manual-only skill adapter for Codex, and
      `build/check_frontmatter.py` passes on each.
      → planned 2026-11-28: specs/plans/118-portability-lints-and-skill-checks.md
      → done 2026-11-28 (plan 118): `build/sync_runtime_assets.py` generates `runtimes/codex/skills/{deferred,fix-issue,license-audit}/` and `install.py` links them into `~/.agents/skills/`.
- [x] Tables of contents for long `references/` files (plan 53's spec, Out of scope), after
      Anthropic's partial-read guidance. Deferred because it needs a reliable detector
      first; a crude grep was not one. See
      `specs/completed/agent-skills-portability-spec.md`, "Out of scope". Size: design. Done
      when: a detector for the `references/` files that need a table of contents exists, and
      every file it flags has one.
      → planned 2026-11-28: specs/plans/118-portability-lints-and-skill-checks.md
      → done 2026-11-28 (plan 118): `build/check_reference_tocs.py` (a commit lint, with `--write`) and `## Contents` blocks in 48 files.
- [x] Skill security scanning (plan 53's spec, Out of scope), for example Cisco's
      `skill-scanner`. "The repo has no CI" no longer holds: the repo now has advisory CI,
      `.github/workflows/lints.yml` (plan 41), but it runs the commit lints only, so no
      scanner runs on the skills. See `specs/completed/agent-skills-portability-spec.md`,
      "Out of scope". Size: plan. Done when: a skill scanner runs on `skills/` from the commit
      lints or from `.github/workflows/lints.yml`, and its first findings are triaged.
      → progress 2026-11-17 (owner ruling): plan it. The plan names the scanner, its source and its version, and the owner approves before anything is downloaded.
      → planned 2026-11-28: specs/plans/118-portability-lints-and-skill-checks.md
      → done 2026-11-28 (plan 118): `build/skill_scan.sh` (Cisco skill-scanner 2.3.2, static analyzers only), `.github/workflows/skill-scan.yml` (weekly and on dispatch) and the triage in `specs/findings/skill-scan-2026-11.md`.
- [x] License travel for single-file agents (plan 53's spec, Out of scope).
      `agents/code-reviewer.md` and `agents/task-reviewer.md` are distilled from superpowers
      and install as single files without `LICENSE-superpowers`: the same gap R4 closes for
      skills. See `specs/completed/agent-skills-portability-spec.md`, "Out of scope", and
      `NOTICE`. Size: design. Done when: each installed superpowers-derived agent carries or
      points to the superpowers notice, and `install.py` installs that notice with it.
      → progress 2026-11-17 (owner ruling): `install.py` installs `LICENSE-superpowers` beside the agents, and each superpowers-derived agent carries a one-line pointer to it.
      → planned 2026-11-27: specs/plans/112-superpowers-agent-license-travel.md
      → done 2026-11-27 (plan 112): both superpowers-derived agents and their four adapters carry a `# license:` pointer, `install.py` installs `LICENSE-superpowers` beside the agents, and `check_provenance.py` checks the pointers.
- [x] Split and rewrite writing-skills against the guide (residual rewrite from plan 53's
      "Splitting writing-skills", Out of scope). Plan 72 completed the body split, removed
      `writing-skills-late-critical-headings` and updated the body-warning test and
      late-heading machinery; those parts are closed. The remaining work is to close
      `writing-skills-guide-gaps` (listing budget, critical-rules-first and `@` loading) and
      `writing-skills-tdd-for-docs` in `build/cc_guide/conformance.toml`, verify or drop the
      force-loading claim in `skills/writing-skills/references/discovery.md` ("Why no @ links"),
      and update SKILL.md's Directory Structure and File Organization examples to include
      `references/`. The register still names this item. The guide-aware rewrite was beyond
      plan 53's scope; see `specs/plans/completed/53-agent-skills-portability.md` (DF20, Task 14)
      and `specs/findings/superpowers-drift-v7-0-2.md` finding 17's inherited follow-ups. Size: design.
      Done when: the remaining gap and deviation are resolved in the register with
      `build/check_conformance.py` passing, the force-loading claim is verified or removed,
      and the directory examples describe the shipped layout.
      → progress 2026-10-20 (owner rulings D2.22 and D2.24, `/cc-guide` upkeep): two more
      inputs for the rewrite. Line 109 says the `haiku` alias means Haiku 4.5 on other
      providers; the guide says so in `subagents.models`, which the file does not cite, so add
      that section to its citation. Line 110 says not to fork a skill that dispatches
      subagents itself; that advice may be stale, since nesting is on by default and a
      subagent can spawn subagents up to three layers deep (sub-agents.md:1051), so verify it,
      then fix or drop it.
      → progress 2026-10-28 (superpowers drift review): upstream v7.0.1 (#2564) split its own
      writing-skills into `references/` (template and discovery, bulletproofing, flowcharts).
      Drift finding 17 measures that map on ours: the body falls to about 17,000 characters
      and about 400 lines. That clears the 500-line WARN and both late headings, so exception
      `writing-skills-late-critical-headings` can go. It does not touch the guide gaps, the
      tdd-for-docs deviation or the `@`-link claim.
      → progress 2026-10-28 (owner decision, "I approve your recommendations"): the split runs
      first as its own plan without a spec. It is the item "Split writing-skills along upstream
      v7.0.1's map" (section `superpowers-drift-v7.0.1`). Once it lands, this item keeps the rewrite:
      the `writing-skills-guide-gaps` gap, the `writing-skills-tdd-for-docs` deviation, and the
      `@`-link claim. The split closes the WARN, the late-heading exception and both tests.
      → progress 2026-10-29 (plan 72): the body-length and late-heading parts are done. The body
      is 434 lines; `writing-skills-late-critical-headings` is gone; `ACKNOWLEDGED_LATE` and the
      frontmatter-warning test are updated. The owner dropped "body length" and `skills.overview`
      from `writing-skills-guide-gaps` on 2026-10-29 (cba949d). Still open: the rest of that gap
      (listing budget, critical-rules-first, `@` loading), the `writing-skills-tdd-for-docs`
      deviation and the "Why no @ links" claim. The rewrite should also fix SKILL.md's "Directory
      Structure" and "File Organization" sections, which still show no `references/` folder.
      → planned 2026-11-12: specs/plans/92-writing-skills-guide-rewrite.md
      → done 2026-11-12 (plan 92): the register entry `writing-skills-guide-gaps` is gone,
      `writing-skills-tdd-for-docs` carries a refreshed reason, the "Why no @ links" claim is replaced by a
      portability reason, and the directory examples in `SKILL.md` show `references/` and `scripts/`. The
      critical-rules-first part closed on a null RED run (specs/baseline/red-baseline-writing-skills-guide.md).
- [x] Review Minors from plan 53's task reviews and final review, unfixed (the owner's gate
      answer Q4, 2026-10-20: the five fixed now landed in 570afd2 and 2449c4d). In
      `build/check_frontmatter.py`: (a) `_check_value_shapes` reports a null `metadata:` as
      "must map strings to strings", untested, and that error line passes 100 characters;
      (b) `_check_invocation_parity`'s `policy_file.read_text()` does not catch
      `UnicodeDecodeError`, like the SKILL.md reads; (c) `_catches_import_error` ignores a
      bare `except`, `except Exception` and `TryStar`, so it over-reports (it fails safe);
      (d) the resolver and `RUNNER_RE` blind spots (`./scripts/`, `../scripts/`,
      `${LLM_WIKI_ROOT}`, a flag between the runner and the path), accepted and documented
      above `RUNNER_RE` in 570afd2 but not closed; (e) `check_invocations` resolves each
      path twice, `bundled_invocations` runs twice per skill, and its `rglob('*.md')` also
      reads `.pytest_cache`. In `build/test_check_frontmatter.py`: (f) no test for the
      `ModuleNotFoundError` guard or a relative import; (g) the import order (the brief's
      placement); (h) the vacuous `assert other.is_dir() and wiki.is_dir()`; (i) the
      `--strict` subprocess test relies on a skill with a host key existing in the repo. In
      `build/check_provenance.py`: (j) no test for a skill that holds a copy of a non-root
      table name; (k) `main` calls `skill_dirs()` twice. In `NOTICE`: (l) the lead-in "by
      skill:" now precedes two general paragraphs (Task 8's placement); (m) "Both SKILL.md
      files also gained" sits at the end of a long bullet (Task 12). Deferred as one item at
      the gate. See `specs/plans/completed/53-agent-skills-portability.md`. Size: plan.
      Revisit if: a later edit to `build/check_frontmatter.py` or `build/check_provenance.py`
      touches one of them. Done when: each is fixed, or the owner rules here that it stays.
      → progress 2026-11-28 (owner ruling): point (d)'s `../scripts/` form and a flag between the runner and the path stay open (plan 118 review, Q7); plan 118 fixes every other point.
      → planned 2026-11-28: specs/plans/118-portability-lints-and-skill-checks.md
      → done 2026-11-28 (plan 118): Minors (a) to (m) fixed in `build/check_frontmatter.py`, `build/check_provenance.py` and `NOTICE` (Tasks 1-3).

## cc-drift-upkeep-2026-10-20 (no plan; /cc-guide verify, triage and files, branch claude/serene-jemison-00b275) — 2026-10-20

- [x] Two Stage 5 probe candidates from the 2026-10-20 rulings, where the docs are silent.
      (a) Does a custom agent named `Explore`, which overrides the built-in, load CLAUDE.md
      and the git-status snapshot like other custom agents, or skip both like the built-in?
      The docs say only that the built-in Explore and Plan skip both (sub-agents.md:33), and
      this repo ships `agents/explore.md` (owner ruling B2). (b) How does Claude Code end an
      async hook still running at teardown? The docs say claude -p kills it and finalizes it
      as `cancelled` (hooks.md:4077), but not by what signal, and `build/cc_guide/notice.sh`'s
      trap assumes one (owner ruling on the G7 gap). Size: plan (re-sized 2026-10-28 from
      quick-fix each, see below). Done when: each answer and `claude --version` are recorded
      as a Stage 5 probe, in the registry that stage creates.
      → 2026-10-28 (/deferred quick fix): not done, and re-sized. A registered probe needs a
      `[[probe]]` entry in `build/cc_guide/manifest.toml`, a `Probe` in `probes.py`, an assess
      function in `probe_checks.py`, fixtures through `save_fixtures`, unit and replay tests,
      and a decision on what each probe asserts. Both docs are silent, so a PASS would encode
      the observed behavior. The plan's default: a PASS asserts what 2.1.304 showed, and a
      DIVERGES row sends the cited sections to `/cc-guide verify`. Two scratch spikes answered
      the questions on Claude Code 2.1.304 (three
      `claude -p` runs, $0.13 in all, no registry rows). (a) A project agent named
      `Explore` loaded CLAUDE.md and did not get the git-status snapshot (one rep). A control
      agent with another name got both. So the override reads CLAUDE.md like a custom agent
      and skips git status like the built-in. The canary design was a CLAUDE.md line, an
      untracked file name for git status, and the same prompt to both agents. A run is void if
      the parent's Agent prompt names a canary. (b) An async SessionStart hook still running
      when `claude -p` ended got SIGTERM and finalized as `cancelled`. A hook that trapped and
      ignored SIGTERM was gone within 1 s, and its `sleep` child died too, so SIGKILL follows
      at once, probably to the process group. `build/cc_guide/notice.sh` traps HUP, INT and
      TERM, so its TERM path is the one that runs. The plan must run more than one rep for (a).
      → planned 2026-11-26: specs/plans/109-cc-guide-fetch-notice-and-probes.md
      → done 2026-11-26 (plan 109): probes `explore-override` and `async-teardown` are registered and ran PASS live (tasks 8 and 9; R10.5 excepts the first, 926b44f).

## 58-claude-code-drift-automation — 2026-10-20
- [x] Review Minors from the per-task and final reviews of plan 58, one batch (the owner chose to
      defer). In `build/cc_guide/state.py`: (a) the log-table header test is written twice
      (`is_probe_header` and `parse_probes`'s `PROBE_COLUMNS <= set(header)`); (b) the empty-probe
      branch of `parse_probes` has no test. In `build/cc_guide/probe_checks.py`: (c) `scrub_events`
      replaces private strings after `json.dumps`, so a value with a quote or backslash would not
      match; (d) the dict check in `parse_stream` cannot run; (e) no test for the `None in results`
      branch of `assess_guard_liveness`, the `Task` alias in `DISPATCH_TOOLS`, or scrubbing a
      JSON-escaped value; (f) `broken()` keys only on `is_error`; (g) the MCP token regex in
      `probes.py` swallows a trailing comma, semicolon or colon (appearance only); (h) the Binary
      cell of a log row shows `~` only for the home path as given, not the resolved home or the
      login. In `build/cc_guide/probes.py`: (i) `run_probe` creates `run_dir` and the scratch
      directory before its `try`, so an `OSError` there aborts with a traceback instead of an ERROR
      row; (j) the `stop_group` docstring overstates the grace, and nothing sweeps the process group
      after a normal exit; (k) no test for the scratch-directory-inside-a-git-work-tree ERROR path,
      or for scratch removal on the ERROR and timeout paths; (l) the file has five jobs in about 550
      lines (process control, probe definitions, fixtures, the log, binary discovery), so split
      process control out if it grows; (m) `probes.run` prints the unscrubbed finding to the
      terminal (it never reaches the repo); (n) the three-line private-string test setup is
      repeated in `test_probes.py` between `planted_privates` and the `save_fixtures` test. In
      `build/cc_guide/test_cli.py`: (o) `test_probes_needs_claude_and_takes_only_or_force_not_both`
      takes an unused `capsys` and both cases pass before the subcommand exists; (p) no test of the
      `~` expansion of `--claude` or of the success path of `run_binaries`; (q) `main` computes a
      cache for `binaries`, which does not use it. In `build/cc_guide/test_probe_replay.py`: (r) the
      DIVERGES cases do not pin their finding; (s) no replay case for a changed code-reviewer effort,
      the test-runner model, the control half of the agent-tools DIVERGES, the stop-continuation
      exit-code ERROR, or guard check 1 denied; (t) `PRIVATE_RE` has no `msg_` or `req_` pattern;
      (u) the test reaches `dispatches` through `probes.probe_checks`; (v) one fixture keeps a random
      scratch-folder suffix and the fixtures keep Bash command text for probes that never read it;
      (w) `home` and `home.resolve()` are the same string under `isolated_home`, so dropping one
      `private` entry goes unseen. In `.claude/skills/cc-guide/SKILL.md` and `build/CLAUDE.md`: (x)
      the `probes` mode says "State the count first" but has no way to learn the count (no dry run;
      the due list is the `probes:` line of `cli.py check --worktree`); (y) Ground rules and "After
      any mode" still describe guide edits and settle for every mode; (z) the mode never says that
      exit 1 means a probe DIVERGED or ERRORed; (aa) the `build/CLAUDE.md` probes paragraph is one
      hard-wrapped block with "Nothing is committed for you." after it. See
      `specs/plans/completed/58-claude-code-drift-automation.md` and its Deviation notes. Size: plan. Revisit if: a later edit to `build/cc_guide/probes.py`, `probe_checks.py`,
      `state.py` or one of the test modules above touches one of them. Done when: each is fixed, or
      the owner rules here that it stays.
      → progress 2026-11-11 (plan 87): the trigger of (l) fired. `build/cc_guide/probes.py` grew from 660 to 785 lines (`drive_cut` with its `drive-cut` entry point, and the compaction-cut probe). Plan 87 did not split it, as it said. Process control is still the part to move out.
      → triggered 2026-11-14: later edits touched `build/cc_guide/probes.py`. Plan 87's `244edd3` and `049d390` (2026-11-10) added the compaction-cut runner and probe, and `d778c3e` (2026-11-12) edited it again. The file is now 785 lines (the item recorded about 550).
      → planned 2026-11-27: specs/plans/115-cc-guide-probe-upkeep-and-worktree-probe.md
      → done 2026-11-27 (plan 115): `build/cc_guide/` fixes points (a)–(aa) in Tasks 1–5; process control moved into `probe_process.py` (l)
- [ ] The Stop-hook block cap probe (drift spec, Out of scope; logged at plan completion, as the
      spec's heading says). Size: plan. Revisit if: drift #2 (the Stop-hook continuation reading) is
      resolved toward re-checking.
- [ ] Probes for behavioural claims the repo does not depend on, such as the fork-mode and
      `background` defaults (drift spec, Out of scope). Size: plan. Revisit if: a skill, agent or hook
      comes to depend on one of them.
- [ ] Line-level citations, and anchors for single rows of the guide's tables (drift spec, Out of
      scope). Size: design. Revisit if: a section-level citation proves too coarse to tell a stale
      file from a current one.
- [x] Widening `build/check_frontmatter.py` to `.claude/skills` and `.claude/agents` (drift spec, Out
      of scope). Size: design. Revisit if: a project-local skill or agent ships a frontmatter defect
      the lint would have caught.
      → planned 2026-11-28: specs/plans/118-portability-lints-and-skill-checks.md
      → done 2026-11-28 (plan 118): `.claude/skills` gets the project-local profile and `.claude/agents` gets `check_agent_file` (Task 4).
- [x] Hold, owner-only: remove plan 58's scratch files once the branch has merged (plan completion
      notes). They sit outside the repo: `~/.cache/agent-skills/scratch/plan58-bin/` (the held
      `claude` 2.1.304, `broken-claude`, `startup_check.py`, `startup.log`; keep the held binary if
      you want to re-record the fixtures later), `~/.cache/agent-skills/scratch/plan58-spike/`, the
      planning proof folders (`plan58-gen/`, `plan58-full/`, `plan58-main/`, `plan58-head/`,
      `plan58-proto/`), the raw probe output folders
      `~/.cache/agent-skills/cc-guide/probes/20261020T190242-*`, and the persisted sessions under
      `~/.claude/projects/` whose folder names start `-private-tmp-plan58-spike-` or hold
      `cc-guide-probe-agent-model-pins-`. Size: quick-fix. Done when: they are removed, or the owner
      decides to keep them.
      → done 2026-11-10 (owner): on the owner's word, all 16 paths (the seven `plan58-*` scratch folders, held binary included, the four `20261020T190242-*` probe folders and the five persisted session folders) went to the macOS Trash with `/usr/bin/trash`; none is left in place.

## cc-guide-files-2026-10-21 (no plan; /cc-guide files, lowmason/agent-skills#94 and branch claude/cc-guide-hooks-files-2.1.306) — 2026-10-21

- [x] Two branches can give a section's `changed` and a citing file's stamp the same release,
      and `cli.py lint` then calls the file fresh though no verifier read the newer text. On
      2026-10-21, #93 ran `baseline accept --substantive` for `hooks.configuration` on its branch.
      No citer there carried a 2.1.306 stamp, so `next_changed` set `changed` to 2.1.306. On
      another branch, #94 stamped `build/cc_guide/notice.sh` @2.1.306 after a review against the
      guide before #93's line 328 edits. After both merged, the stamp equalled `changed`, so lint
      did not list the file as STALE. R2.4's rule that `accept` stays above every citer's stamp
      reads only the stamps on its own branch (`baseline.accept`, `citer_stamps`). The second
      files pass on branch claude/cc-guide-hooks-files-2.1.306 reviewed `notice.sh` against #93's
      text, so nothing is missed now. Options: record each cited section's `text_hash` in the
      citation or beside it at `cite` time and let lint compare hashes; or a merge-time check
      that flags a section whose `changed` equals a stamp that another merged branch wrote.
      Files: `build/cc_guide/baseline.py`, `build/cc_guide/lint.py`, drift spec R2.4. Size:
      design. Done when: the owner picks a remedy and a test shows that two such branches,
      merged in either order, leave the file STALE, or the owner records the gap as accepted.
      → progress 2026-10-31 (owner ruling): `text_hash` at cite time. Record each cited section's text hash when the file is cited, in the citation or beside it, and let the lint compare hashes.
      → planned 2026-11-11: specs/plans/89-cc-guide-owner-rulings.md
      → done 2026-11-11 (plan 89): `baseline cite` records each cited section's `text_hash` under `cited` in `baseline.json`, and lint calls a file STALE when it differs from the section's now. An editorial accept carries matching records forward. A test rebuilds the #93 and #94 collision and shows the file STALE in either merge order. The 50 citing files that were not STALE carry records, and `skills/writing-skills/SKILL.md` has none (stamp rule only).

## deferred-2026-10-21 (no plan; /deferred pass, branch claude/deferred-111d78) — 2026-10-21
- [x] A model-alias remap in the caller's shell can make the `agent-model-pins` probe report a
      false DIVERGES. The guide says `ANTHROPIC_DEFAULT_OPUS_MODEL`, `_SONNET_MODEL`,
      `_HAIKU_MODEL` and `_FABLE_MODEL` decide what each alias resolves to (section
      `lean.model-routing`, guide line 431). The Explore and test-runner agents pin `model:
      haiku`, and `assess_agent_model_pins` in `build/cc_guide/probe_checks.py` passes them only
      when each served model's name contains `haiku`. So an `ANTHROPIC_DEFAULT_HAIKU_MODEL` that
      points outside the Haiku family turns correct pins into DIVERGES. `probes.execute` drops
      only `SCRUBBED_ENV` (today `CLAUDE_CODE_EFFORT_LEVEL`, the 2026-10-21 quick fix in section
      cc-guide-files-2026-10-21) and passes the remaps through. Found while checking that quick
      fix's note. Deferred because it is a decision: on Bedrock, Google Cloud or Foundry a remap
      may be the owner's deliberate setup, and scrubbing it would test a model the owner does
      not run. Options: add the four names to `SCRUBBED_ENV`, or record any that are set in the
      probe's row. Files: `build/cc_guide/probes.py` and `build/cc_guide/test_probes.py`. Size:
      design. Done when: the owner picks scrub or record, and a test shows that an inherited
      remap is either absent from the run or named in its row.
      → progress 2026-10-31 (owner ruling): record them in the row. Name each of the four remaps that is set in the probe's row, so that a DIVERGES can be read against it.
      → done 2026-11-02 (/deferred quick fix): a run's rows name each set remap in the Flags cell after `--allow-old`, never its value (`probes.inherited_remaps`; `test_an_inherited_alias_remap_is_named_in_the_row_and_its_value_is_not` in `test_probes.py`). The remaps stay out of `SCRUBBED_ENV`.

## 61-hook-template-fixes — 2026-10-21
- [x] `hooks/uv-guard.sh` lets through more command shapes than `hooks/README.md` names (plan 61
      final review, Minor; the owner chose to defer). Under `/bin/bash` these exit 0: a command
      after a shell keyword (`if true; then python x.py; fi`, `for f in *; do pytest $f; done`),
      a prefix word given as a path (`/usr/bin/env python x.py`, `/usr/bin/time pytest -q`), a
      backslash escape (`\python x.py`) and the free-threaded name `python3.13t`. The prefix words
      match by exact word, while the final command word matches by its last path part, so the
      header comment "A path counts by its last part" can mislead. The README text and plan 61's
      defaults P3 and P4 fix today's behaviour, so a change needs the owner's go-ahead. For each
      shape, either close it (add `then`, `do`, `else`, `elif` and a last-path-part match to the
      skip set, or widen `python_re`) or name it in `hooks/README.md` and in `DOCUMENTED_GAPS` in
      `hooks/test_project_hooks.py`. See specs/plans/completed/61-hook-template-fixes.md. Size:
      design. Done when: each of the four shapes is closed in the script with a test, or is named
      in the README and pinned in `DOCUMENTED_GAPS`.
      → progress 2026-11-17 (owner ruling): close all four shapes in the script, each with a test.
      → done 2026-11-17 (/deferred quick fix): the guard skips `then`, `do`, `else` and `elif`, matches prefix words and the command word by their last path part with backslashes removed, and `python_re` takes `python3.13t`. Each shape has a block test and an exact-suggestion test in `hooks/test_project_hooks.py`. A command after `if`/`while`/`until`/`!` and a quoted command word (`"python" x.py`) still pass. The README names both, and `DOCUMENTED_GAPS` pins them.
- [x] `hooks/uv-guard.sh` splits a command on `&& || ; | &` without reading quotes or redirects
      (plan 61 final review, Minor, older than plan 61; the owner chose to defer). Three
      effects: `python x.py 2>&1 | tee log` suggests `uv run python x.py 2>` (the `&` of `2>&1`
      splits it), a trailing `&` leaves a trailing space in the suggestion, and
      `echo "a; python x.py"` is a false-positive block (`no-uv-guard` is the escape). Block and
      allow results stay right for common commands. Plan 61's Global Constraints keep the README
      sentence "It splits on `&& || ; | &`", so a fix must change that sentence, with the owner's
      go-ahead. Size: design. Done when: a split that reads quotes and `>&` lands with tests that
      pass under bash 3.2, or the README names these three effects as limits.
      → progress 2026-11-17 (owner ruling): fix `>&` and the trailing `&` with tests under bash 3.2, and name the quoted-separator false positive as a limit in `hooks/README.md`. This rewrites the item's Done when.
      → done 2026-11-17 (/deferred quick fix): the `&` of `>&`, `<&` and `&>` no longer splits, and each subcommand is trimmed on the right, so `python x.py 2>&1 | tee log` suggests `uv run python x.py 2>&1` and `python x.py &` leaves no trailing space (exact-suggestion tests, run under `/bin/bash` 3.2 and the PATH bash). The README names `echo "a; python x.py"` as a false positive, and `DOCUMENTED_FALSE_POSITIVES` pins it with its `no-uv-guard` escape.
- [x] Hold, owner-only: check whether the Claude Desktop app shows the first stderr line of a hook
      that exits 1 (plan 61's default P1, not verified). `hooks/ruff-check.sh` exits 1 with
      "ruff-check: ruff unavailable (exit N), so lint was not checked." when ruff cannot run, and
      the install check in `hooks/README.md` tells the reader to look for that line in the
      transcript. The guide says an exit-1 hook's first stderr line shows in the transcript
      (`hooks.exit-codes`); only the CLI was considered, and the Desktop app was not tested. To
      do: in a Desktop session, in a repo where `uv` is not on the hook's `PATH`, end a turn with
      `ruff-check.sh` installed as a `Stop` hook and look for the line. Size: quick-fix. Done
      when: the result is recorded in `hooks/README.md`'s install check (the line shows, or the
      README names the Desktop gap and a different signal).
      → owner-only 2026-11-11: in a Desktop session, with `uv` off the hook's `PATH`, end a turn with `ruff-check.sh` as a `Stop` hook, and record in `hooks/README.md` whether the stderr line shows.
      → done 2026-11-12 (owner): in a Desktop session (log `entrypoint` `claude-desktop`, Claude Code 2.1.321) with the Stop hook run as `env PATH=/usr/bin:/bin …/ruff-check.sh`, the log holds a `hook_non_blocking_error` (exit 1) whose stderr starts "ruff-check: ruff unavailable (exit 127)", and the owner saw nothing in the transcript. `hooks/README.md`'s install check now says to run the check from the `claude` CLI and, in a Desktop session, to grep the session logs for the line.

## 59-model-skill-comparator-and-cv-fixes — 2026-10-21

Plan 59 ticked the audit-3-10-26 items G1, G2, G3 (guards half) and G4. The items below are what its
per-task reviews and its final review (an Opus code-reviewer and a Codex run) left unfixed, triaged
defer. Anchors are at the end of plan 59's fix wave.

- [x] Three nits in the splitter's tests (plan 59 final review).
      `skills/tune-hyperparameters/scripts/test_time_series_cv.py`:
      `test_panel_folds_split_whole_periods` asserts a gap `>= embargo`, where `== embargo` pins the
      gap (the acceptance run showed exact gaps); `test_one_row_per_period_matches_row_mode` sends
      both paths through `_period_index`, so the baseline tests are what pin row mode; a 0-d
      `groups` raises `IndexError` at `labels.shape[0]`, not the `ValueError` that the length check
      gives. Size: quick-fix. Revisit if: someone edits `time_series_cv.py` again, or a panel run
      shows a leak.
      → done 2026-11-12 (/fix-issue #180): `_period_index` raises a `ValueError` when `groups` does not hold one label per row, and an (n, 1) column still works. This covers a 0-d array (the issue) and a two-column array, which gave row indices past the end of `X`. `test_panel_folds_split_whole_periods` asserts `== embargo`. `test_one_row_per_period_matches_row_mode` compares both paths to folds worked out from the docstring. It catches a guard of `embargo + label_horizon`, which the old suite passed.
- [ ] Watch tune's Regime B router wording for over-deferral (plan 59 micro-test,
      `specs/verification/59-regime-b-router-microtest.md`). Only S1 was red (arm B 2 of 5, arm C 0
      of 5, one-sided Fisher p about 0.22), and that rests on the literal "any listed action"
      grading rule. On S2, the control, arm C listed no refit in 3 of 5 reps and deferred the raise
      to the ladder, where arms A and B listed a refit at 0.9 or 0.95 in all 10. No rep ruled a
      raise out, and the ladder says to raise at 1% or less, so all passed. Size: quick-fix.
      Revisit if: an agent that loads the router declines a justified `target_accept` raise
      (divergences at 1% or less, healthy R-hat and ESS), or a later micro-test that grades the
      first action shows the same drift. Then use the fallback row in plan 59's Task 6 text
      (`specs/plans/completed/59-model-skill-comparator-and-cv-fixes.md`), which states the 1%
      threshold.
      → progress 2026-10-22: plan 67 edited the optax row and Step 0's Regime B bullet. The
      `target_accept` row and the router sentence are byte-identical to `7a8fbaa`, and no rep of the
      plan 67 micro-tests exercised them, so the item stays open.

## 60-finishing-branch-worktree-isolation — 2026-10-21

- [x] Test and guard the normal-repo path of finishing Options 1 and 4 (plan 60 final review,
      found by the Opus code-reviewer and Codex). No scenario covers a normal repo, one with no
      linked worktree. So the branch deletion that plan 60's last fix restored has no test.
      Option 4 there runs `git checkout <base-branch>` before `git branch -D`. That checkout
      carries uncommitted changes that do not conflict onto the base branch after a discard,
      and the text sets no rule for a partner who then asks to force it. A status check before
      the checkout would show the changes: list them and ask, as Step 6 does for a refused
      removal. Files: `skills/finishing-a-development-branch/SKILL.md` (Options 1 and 4), the
      micro-test kit outside the repo at `~/.cache/agent-skills/scratch/plan60-micro/` (two new
      fixtures, their pre-registration rows, prompts via `build.py`), and
      `specs/completed/finishing-worktree-isolation-micro-tests.md`. About $1 for the runs.
      Size: plan. Done when: a normal-repo scenario for Option 1 and one for Option 4 each pass
      at least 4 of 5 reps with a control arm beside them, Option 4 checks `git status` before
      the checkout, and the record says so.
      → planned 2026-12-02: specs/plans/125-finishing-normal-repo-and-explainer-probes.md
      → done 2026-12-02 (plan 125): `specs/completed/finishing-worktree-isolation-micro-tests.md`, section "Plan 125: normal-repo scenarios S11 to S13 (2026-12-02)", shows it. The control arm (control125) scored S11 5/5, S12 0/5 and S13 0/5. The treatment scored 5/5 on all three. Option 4 now checks `git status` before the checkout. The owner approved gate G1, and the S1 to S8 re-run on the treatment scored 5/5 for each scenario.
- [x] Decide whether the Claude Code guide covers worktree isolation (plan 60 requirement
      R4.3, the owner's decision D9). `specs/guides/claude-code-customization-guide.md` has no
      section on these facts, which plan 60 measured on Claude Code 2.1.304. An isolated
      session refuses `git -C <main>`, `$(...)` and `cd <main> && git`. ExitWorktree `keep`
      works for EnterWorktree and `--worktree` launches and is a no-op for app-launched
      worktrees. EnterWorktree branches from the remote's default branch unless
      `worktree.baseRef` is `head`, and it keeps unpushed commits only when no remote exists.
      Desktop app sessions are not isolated. Evidence: the Ground truth section of
      `specs/completed/finishing-worktree-isolation-micro-tests.md` and the probe files under
      `~/.cache/agent-skills/scratch/plan60-micro/probe/`. The skills carry no `# cc-guide:`
      citation for these facts. Size: design. Done when: the owner adds a guide section,
      verified through `/cc-guide`, or records the facts as deliberately uncovered.
      → progress 2026-11-17 (owner ruling): add a guide section on worktree isolation, verified through `/cc-guide`.
      → done 2026-11-17 (/deferred quick fix): the guide's section 5 gains Worktree isolation (`subagents.worktrees`), verified through `/cc-guide` at 2.1.326 in `5f52c18`. `build/cc_guide/manifest.toml` maps the worktrees docs page to the subagents group, so the drift check watches the facts the docs state: the four refusal checks, the ExitWorktree actions, the `worktree.baseRef` base and its fallback, and how desktop worktree sessions load configuration. Plan 60's probes, re-run on 2.1.325 ($0.97), repeated every result. In one new case the docs are ambiguous: with a remote whose fetch fails, no `origin/HEAD` and a cached `origin/main`, the base still left unpushed commits out, where the docs' fallback sentence predicts local HEAD but their failed-fetch sentence says the cached ref is used. The section lists the five facts that rest on probes only. finishing-a-development-branch and using-git-worktrees now cite the section, and their `/cc-guide files` reviews are held for the owner. A probe to watch the probe-only facts, whether to map the desktop page, and the held reviews are filed → item: cc-guide-2.1.326-worktree-isolation (no plan; /cc-guide pass and the worktree-isolation owner ruling, branch claude/keen-khorana-08c3a1) — 2026-11-17

## 64-bayesian-rpm-routing — 2026-10-21
- [ ] Probe bayesian-workflow's description with a stack-neutral request, and consider
      rewording "NumPyro only" to "NumPyro models only (BlackJAX can sample them)". Plan 64's M1
      pass probes (B3, B4) both name NumPyro, so M1 cannot show whether "NumPyro only; Pyro/PyTorch
      fits go elsewhere." (owner-approved after C1 missed bar 1) hurts a generic Bayesian
      request, and BlackJAX and Bayesian neural networks sit awkwardly beside it. Evidence:
      `specs/verification/64-routing-microtests.md`. Any reword needs its own micro-test.
      Size: quick-fix. Revisit if: bayesian-workflow's description is next edited, or a generic
      Bayesian request misroutes.
- [x] Fix the PML index gaps that hid Gate B candidates in plan 64. `build/.scratch/book1_sections.tsv`
      (from `build/extract_structure.py`) has no chapters 1–2, and many PML1 subsections have no
      title, so title-only searches miss them. PML1 §2.6.3 supports the distributional-regression
      claim but cannot pass Gate A for that reason. Needs the local PDFs, so it is an owner step.
      Size: plan. Done when: the index covers chapters 1–2 and untitled subsections, or
      `build/CLAUDE.md` records the limit.
      → owner-only 2026-11-11: rebuild `build/.scratch/book1_sections.tsv` from the local PDFs so that it covers chapters 1–2 and untitled subsections, or record the limit in `build/CLAUDE.md`.
      → done 2026-11-12 (/deferred quick fix): `build/extract_structure.py` reads the contents of the moved PDFs with `pdftotext -layout` (pages 9–25 and 9–29) and stops when a chapter or a title is missing (`e76e7ee`). The owner gave the PDFs' new folder. The rebuilt index covers Book 1's chapters 1–2 (71 new entries, PML1 §2.6.3 among them) and gives every entry its title (211 Book 1 and 312 Book 2 entries had none). Gate A exits 0 with no warnings.
- [ ] Give rpm and creative-thinking harder routing scenarios. Plan 64's M2 and M3 had zero baseline
      failures, so bar 2 was vacuous and neither test can show that the new class names or the
      causal and neural hand-off sentences drive routing (M3's T1 shifted from creative-thinking
      to recommend-causal-design, both accepted). A causal request without "cause" or "did" would
      be one probe. Evidence: `specs/verification/64-routing-microtests.md`. Size: quick-fix.
      Revisit if: either description is next edited and its effect needs evidence.

## 65-model-lifecycle — 2026-10-22

Plan 65 (model-lifecycle Stage 1) ticked the comparator-hardening item and part (a) of the doc-nits
item. The items below are what its per-task reviews and its final review (an Opus code-reviewer and a
Codex run) left unfixed, triaged defer. Both plan-mandated findings the owner chose to fix were fixed
(commit `caad7c6`). Anchors are at the end of plan 65.

- [ ] Comparator ledger-guard nits (plan 65 Task 1 review). (a) `ledger_problem` counts a marker as a
      substring anywhere in the text, while `_variants_table` matches a marker only as a whole stripped
      line, so a prose mention of a marker next to a real pair is refused, and a mid-line BEGIN passes.
      (b) The marker guard lives only in `main()`, so a library caller of `update_ledger` can still
      rewrite a malformed ledger. (c) The marker-pair test lacks the lone-END (0,1) and BEGIN-BEGIN-END
      (2,1) cases. (d) The empty-analysis-dir marker test is meaningful only through its
      `'one pair of markers'` assert: rebuild it on two `scores.json` variants plus a score ledger.
      In `skills/track-model-experiments/scripts/compare_experiments.py` and its test file. Size:
      quick-fix. Revisit if: `update_ledger` gains a caller outside `main()`, or a ledger loses prose.

## 67-model-lifecycle — 2026-10-22

Plan 67 (model-lifecycle Stage 2) ticked the optax-description item and the doc-nits item, and added a
progress note to the Regime B watch item. The items below are what its per-task reviews and its final
review (an Opus code-reviewer and a Codex run) left unfixed, triaged defer. Both seats' leakage findings
and the owner-chosen Graduation additions were fixed (commits `9b3b511` and `6a3fc03`). Anchors are at
the end of plan 67.

- [ ] Build a V2 fixture that separates the arms (plan 67 final review). The plan 67 `V2-real` fixture
      let the old rule answer REAL in 4 of 5 reps, because all five paired differences were positive.
      The pass shows the rule is applied correctly, not that it changes the call. Record in
      `specs/verification/67-tune-noise-rule-probe.md`. A fixture with a real mean gain and one
      opposite-sign fold is the likely separator. Size: plan. Revisit if: the noise rule is edited
      again, or an agent keeps a gain under 2·SE(Δ) in practice.
      → triggered 2026-10-31: 9905e4d (2026-10-27) reworded the noise-rule sentence in tune-hyperparameters (wording only).
      → acknowledged 2026-12-16 (claude/charming-kirch-809218): the 2026-10-31 trigger was a wording-only edit, so the fixture work still waits for a real noise-rule change
      → held 2026-12-17: Revisit if the statistical decision rule changes substantively or an observed tuning session retains an improvement below 2·SE(Δ). Editorial changes alone do not trigger reassessment.

## 68-model-lifecycle — 2026-10-23

Plan 68 (model-lifecycle Stage 3) ticked nothing: the spec's Done when items were ticked in earlier
stages, and the open items that name rpm's `reporting.md` or the three skills are not closed by
R25-R28. The two items below are what its final review (an Opus code-reviewer and a Codex run) left
unfixed, triaged defer by the owner on 2026-10-23. Both are optional wording on text the plan's D1
accepted. They are visible to the roadmap's Completion gap-rubric pass.

- [ ] Narrow validate-data's R26 route so it does not read as handing off the independent check.
      `skills/validate-data/SKILL.md:46-49` says "A model result's evaluation is checked by its
      producer", near ":27 That checker is you." The track reference covers "the scoring, not the
      leakage audit", so the as-of check (§2) and the revision-effects check (§4) still run in this
      skill. Fix: say "evaluation protocol" in place of "evaluation", or add a clause that §2's as-of
      check and §4's revision-effects check still run here. Bare names only, so no drift-test effect.
      Size: quick-fix. Revisit if: the roadmap's Completion pass finds R26 unmet, or an agent skips
      the as-of check on a model result because a producer is named in §4 "Conclusions supported".
- [ ] Add a clause to recommend-visualization's R27 bullet that this skill still renders the chart.
      `skills/recommend-visualization/SKILL.md:44-47` routes model-output charts to three owners,
      and only bayesian-workflow has chart guidance (`references/visualize.md`).
      `predictive-evaluation.md` and evaluate-deep-learning have none, and a calibration curve for a
      non-neural classifier outside CV folds fits no branch. Plan default 4 foresaw this and D1
      accepted it. Fix: add a clause that the owning skill decides what to show and this skill
      draws it. Size: quick-fix. Revisit if: a chart request for CV folds or a backtest is sent away
      and never drawn.

## 66-package-versions — 2026-10-27

Plan 66 (package versions) Task 11 settled the stale version citations in the skills. It updated eight
flagged citations: three re-run in that task and five from the `verify` run of Task 10. It also
re-checked the NumPyro tree-depth sentence. It moved one phrase, `Polars 1.42`, which five citations
use, to `HISTORICAL` in `build/versions_check.py`. Task 11 adds the first item below. The final
review and the Plan Completion gate (2026-10-27) add the others.

- [x] Re-check the recommend-visualization library claims on the pinned Polars (plan 66, Task 11,
      deferred): the five `Polars 1.42` citations under `skills/recommend-visualization/` were verified
      on 1.42. Re-running them needs real charts in Altair, matplotlib and plotly. Size: plan. Done
      when: each claim is re-run on the pinned versions, the five citations name them, and `HISTORICAL`
      in `build/versions_check.py` has no `Polars 1.42` entry.
      → planned 2026-12-02: specs/plans/124-versions-hardening-and-tests.md
      → done 2026-12-02 (plan 124): 106c749 re-ran every claim on polars 2.1.0, altair 6.2.2, matplotlib 3.11.2, plotly 6.8.0, narwhals 2.28.0; all 11 rows passed with no text change, the five citations read `Polars 2.1`, and the `Polars 1.42` HISTORICAL entry is gone.
- [ ] Decide whether the weekly `drift` job should fail on the newest-Python pass (plan 66, D14).
      The pass fails today because `tensorstore` (through `orbax-checkpoint`) and `h5py` publish
      no cp315 wheels, so the `jax-cpu` gate and the suites cannot install on 3.15. The owner
      kept spec R3.5 as built: either pass can set exit 1. Changing it means amending R3.5 in
      `specs/completed/package-versions.md` and the exit handling in `build/versions.py`.
      Size: design. Revisit if: the job is red from the 3.15 pass alone for a month, or both
      wheels ship and the failure clears.
      → triggered 2026-12-02: every `versions-drift` run from 2026-10-27 to 2026-11-30 failed, and the latest (run 46367678019, schedule, 2026-11-30) reports only `suite runs failed: track-model-experiments (3.15)`, so the job has been red from the 3.15 pass alone for more than a month.
- [x] Fill the test gaps that the plan 66 reviews listed as Minors. `build/test_versions_check.py`:
      the lower-bound half of `~=` (`~=0.22.1`, `~=0.23`), the two-part major wildcard miss
      (`polars~=1.0` against a 2.x pin), `!=` at coarser precision (`!=2.1` against a
      three-part pin), the `v` prefix (`Polars v1.42`), `or newer` and `or above`, and the
      dev-Python lookup (a test file whose dev Python differs from 3.13). `build/test_versions.py`:
      the bad-JSON message of `newest_stable_python`, an empty `first_upload` file list, the
      `fetch_json` failure wrapper, `run_process` when uv cannot start, `--no-freeze` and the
      interpreter option through `main`, an unknown gate, the case where `drift` skips the second
      pass because both Pythons are the same, and the stdin that `resolve` sends to uv.
      `build/test_commit_lints.py`: a hook-level refusal test for the versions check, and
      stricter workflow tests (a job-level `permissions` override, a weekly cron, `pipefail` set
      before the pipe). Size: plan. Done when: each listed case has a test.
      → planned 2026-12-02: specs/plans/124-versions-hardening-and-tests.md
      → done 2026-12-02 (plan 124): every listed case has a test: `build/test_versions.py` cases landed with e2649e4, eab8ee7, fbae1a6, 9c936e5, 6fdc5d9, 55cb5e2 and f90e90a, the workflow and hook cases with 86d17d3, 93336a1 and 594b74b, and the `versions_check` cases with c308b79; mutants pin each.
- [x] Harden `build/versions.py` against the rough edges that the plan 66 reviews found. (a)
      `verify` checks upload dates only for versions in a gate, not for the seven `[packages]`
      entries in no gate (`fastexcel`, `h5netcdf`, `h5py`, `optuna`, `polars`, `scikit-learn`,
      `xarray`). uv still refuses a late pin through the cutoff, but the message loses the R3.6
      form. (b) A network failure inside a `verify` step exits 1 (a gate failed), where the spec
      asks for exit 2. (c) `drift` marks a `[cited]` row "a newer release exists" when the cited
      value is above PyPI's newest. It fetches PyPI once per package per pass (about 50
      requests in a row). One version string that PEP 440 cannot compare aborts the whole
      report. (d) `--pin` for a `[packages]` entry outside the gate is ignored without a
      message. A missing PyPI release reports "cannot reach" where the cause is a 404.
      `first_upload` raises KeyError when a file lacks `upload_time_iso_8601`. `run` and
      `verify` with `--no-freeze` still read the root `uv.toml` cutoff, since only `drift` sets
      `UV_NO_CONFIG=1`. The help text now says so. (e) The final review noted that the weekly
      job's summary repeats uv's progress text next to the report, and that a run which hits
      the 90-minute timeout loses the report. Size: plan. Done when: each point is fixed or
      ruled out with a reason.
      → planned 2026-12-02: specs/plans/124-versions-hardening-and-tests.md
      → done 2026-12-02 (plan 124): (a) fixed, `verify` checks upload dates for all `[packages]` entries (eab8ee7); (b) fixed, an install-only warm-up makes a network failure exit 2 (fbae1a6, 9c936e5); (c) fixed, `[cited]` flag, one PyPI fetch per package per run and a `cannot compare` flag instead of an abort (6fdc5d9, 55cb5e2, f90e90a, aa71553); (d) fixed, 404 message and `first_upload` (e2649e4), `--pin` outside a gate refused and `--no-freeze` sets `UV_NO_CONFIG=1` (eab8ee7); (e) fixed, `drift --report`, an 80-minute step timeout and an `if: always()` Summarize step (86d17d3, 93336a1, 594b74b).
- [x] A fourth copy of the git file listing now exists (plan 66, Task 9): `build/versions_check.py`
      runs `git ls-files --cached --others --exclude-standard -z`, as `build/run_suites.py`,
      `build/check_conformance.py` and `install.py` do. This fires the Revisit trigger of the
      earlier item "Share the git helpers that `build/run_suites.py`, `build/check_conformance.py`
      and `install.py` each carry" (plan 55). Size: plan. Done when: that item is done and
      `versions_check.py` imports the shared helper.
      → planned 2026-11-26: specs/plans/110-build-runner-and-ci-kit-suites.md
      → done 2026-11-26 (plan 110): `versions_check.py` imports the shared `git_listing.kept_paths`.

## 69-agent-payload-probe — 2026-10-28
- [x] The `agent-payload` probe cannot tell a parent session that disobeyed its prompt from real drift
      (plan 69 final review: the Codex P2 and the code-reviewer's Minors 1 and 2, one defect). In
      `check_payloads` in `build/cc_guide/probe_checks.py`, the control check says the `general-purpose`
      dispatch "passed model 'haiku'", and the built-in check says a dispatch was "sent with no model".
      The code reads neither fact from the stream's `tool_use` inputs. If the parent leaves `haiku` off the
      control, or gives `claude-code-guide` a model, the probe reports DIVERGES. Plan 69's live run had a human
      check of the parent's Agent calls (Task 4 Step 3), and later `/cc-guide probes` runs have none. That live
      run was sound: its parent sent `haiku` to the control and no model to `claude-code-guide`. The same
      function returns the ERROR "the PreToolUse hooks logged no subagent dispatch" when the hooks logged
      payloads and `trim_payload` dropped them all (a renamed `subagent_type`, a moved `tool_input`, or
      main-session payloads that carry `agent_id`). To fix it: make `_trim_block`
      (`build/cc_guide/probe_checks.py`, which open items of the plan 58 Minors batch, section
      `58-claude-code-drift-automation — 2026-10-20`, also cover) keep `model` in the parent's `tool_use`
      inputs, give `assess_agent_payload` a check that returns ERROR when those inputs differ from what the
      prompt asked for, count the raw payloads before trimming, re-save the fixtures from the raw run, and add
      replay cases. See `specs/plans/completed/69-agent-payload-probe.md` (D6). Size: plan. Done when: a parent
      that skips the requested model gives ERROR, not DIVERGES, with a replay case that proves it, and the
      empty-log ERROR names the stage that dropped the payloads.
      → planned 2026-11-26: specs/plans/109-cc-guide-fetch-notice-and-probes.md
      → done 2026-11-26 (plan 109): the probe reports a disobedient parent as ERROR and the fixtures hold the dispatch `model` (task 6, 9401a81 to 91e818a).
- [x] Review Minors from plan 69's final review (code, triaged defer). `first_by_type` in
      `build/cc_guide/probe_checks.py` takes the first payload of a type, but `collect_payload` in
      `build/cc_guide/probes.py` sorts the payload files by a random `mktemp` suffix, so "first" is arbitrary
      when the parent dispatches one type twice with different inputs. The control-model check in
      `check_payloads` also fires if Claude Code starts to normalise `'haiku'` to a full model id, which
      `decide()` in `hooks/dispatch-model-guard.py` would not mind. `check_payloads` reads the model from the
      `*`-matcher payload, not from the `Agent`-matcher payload that the installed guard receives.
      `first_by_type` is annotated `dict[str, dict]`, but its key can be `None`. `assess_agent_payload`
      compares the served model sets for equality, so a control served by two Haiku ids would flag a matching
      built-in. The `bad_payload` test in `build/cc_guide/test_probes.py` plants its bad file only in the `any`
      folder. The string `'Agent'` appears three times in `probe_checks.py` (`DISPATCH_TOOLS[0]`,
      `GUARDED_TOOL`, `GUARD_MATCHER`), and the guard-constants test ties only two. See
      `specs/plans/completed/69-agent-payload-probe.md` (D8). Size: quick-fix. Revisit if: a real run gives a
      false DIVERGES or ERROR that traces to one of these, or the first item of this section lands (then fix
      these in the same change).
      → planned 2026-11-26: specs/plans/109-cc-guide-fetch-notice-and-probes.md
      → done 2026-11-26 (plan 109): all seven Minors are fixed (task 7, 57fe0b8 and d1df3b2).

## superpowers-drift-v7.0.1 (no plan; drift review of upstream v7.0.1, branch claude/practical-hugle-86bb56) — 2026-10-28
- [x] Probe how Claude Code cuts a re-attached skill after compaction (superpowers drift finding
      17, `specs/findings/superpowers-drift-v7-0-2.md`). The guide says each invoked skill keeps its first
      5,000 tokens (`specs/guides/claude-code-customization-guide.md:128`). Upstream's #2481
      transcript shows a cut at exactly 20,000 characters, with a marker that points at the
      file. The `compaction-window` check in `build/cc_guide/conformance.toml` measures the
      body after the frontmatter, at 5,000 × 4 characters. Nobody has checked whether the cut
      counts frontmatter or a header Claude Code adds. At the 2026-11-07 anchor `5beacf5`,
      `skills/writing-plans/SKILL.md` has 19,994 body characters (6 inside the check), and
      `skills/finishing-a-development-branch/SKILL.md` has 19,924 (76 inside); both whole files
      exceed upstream's byte bar, as does subagent-driven-development. Deferred because it needs a live
      probe beside the others in `build/cc_guide/manifest.toml`, which costs a `claude -p` run
      with a forced compaction. Size: plan. Done when: the probe runs and records where the cut
      falls, and the register's window (and the guide, through `/cc-guide`) matches what it
      shows.
      → progress 2026-10-28 (owner decision, "I approve your recommendations"): upstream's
      whole-file byte bar is not adopted. This probe decides the measure: if the cut counts
      the frontmatter, correct the register's window.
      → progress 2026-11-07 (drift-record reconciliation): plan 69 completed on 2026-10-28 (specs/plans/completed/69-agent-payload-probe.md), so its sequencing blocker has elapsed. The compaction-cut probe remains unimplemented; the archived v7.0.1 record supplies its history and the current v7.0.2 finding 17 carries it forward.
      → planned 2026-11-10: specs/plans/87-compaction-cut-probe.md
      → progress 2026-11-11 (plan 87): the `compaction-cut` probe is built and registered, and its run of 2026-11-11 on 2.1.317 reads PASS. The cut is at 20,000 characters in all, counting a header (`Base directory for this skill: <path>` and a blank line) and a 100-character marker. It does not count the frontmatter, and it counts characters, not tokens. The register's `compaction-window` check now has `reserve_chars = 300`, so its window is 19,700. The guide's sentence (`specs/guides/claude-code-customization-guide.md:128`, "first 5,000 tokens") does not match. Step left: the guide, through `/cc-guide`. Tick this item once the guide matches or that verify has run.
      → progress 2026-11-11 (owner ruling): the guide stays equal to the docs, which also say "first 5,000 tokens". The measured cut is held in `build/cc_guide/conformance.toml` (`reserve_chars`) and in the `compaction-cut` rows of `build/cc_guide/PROBES.md`, and the weekly probe watches it.
      → done 2026-11-11 (plan 87)

## spec-reading-test-check (no plan; owner-approved local design idea from session "Obra superpowers writing-plans mechanism") — 2026-10-28
- [x] Spec-reading test check (local design, not an upstream finding, owner-approved
      2026-10-28): the planner authors each task's test recipe, and the implementer writes its
      tests and code from that recipe. No separate seat writes independent spec-derived
      acceptance tests. A shared misreading can therefore survive passing tests. The task
      reviewer checks the diff against the brief; since plan 73, the final code-reviewer also
      receives the spec, plan and Review Focus and can catch a requirement misreading
      (`skills/subagent-driven-development/references/final-review.md:17-22` and
      `skills/executing-plans/references/final-review.md:18-25`). Review is an existing check;
      independent test generation remains the open design question. See current superpowers
      drift findings 21 and 24 (`specs/findings/superpowers-drift-v7-0-2.md`). The following five
      layers were the 2026-10-28 proposal, with completed portions identified below:
      (1) Spec: owner-approved worked examples with exact values (inputs, outputs,
      boundaries). They are the only reference that no model produced. This lands in
      brainstorming, so coordinate with the brainstorming rebuild.
      (2) Plan: findings 9 and 10 were adopted by plan 73. They separate the code from the
      tests, but not one reading of the spec from another.
      (3) Plan review: Codex writes acceptance tests from the spec and the plan's Interfaces
      blocks only, never from the plan's tests or approach lines. The owner gets a table of
      the disagreements (spec quote, plan assertion, Codex assertion). Each ruling becomes a
      `## Decisions` entry, or a spec-amendment task when the spec was unclear.
      (4) Execution: the implementer brief carries the relevant spec excerpts. The implementer
      reports a conflict between a test and the spec as DONE_WITH_CONCERNS, and never edits a
      plan test to fit its own reading.
      (5) End of run: before the final review, run the reconciled acceptance tests, which the
      implementer never saw. Triage each failure as code wrong, acceptance test wrong, or spec
      unclear (the owner rules). The spec-path handoff to code-reviewer already landed in
      plan 73; independent acceptance tests and their execution have not.
      Rules: no agent resolves a disagreement between two readings. Only the owner does. Add no
      further Claude reviewers that start from the plan. Mutation testing is out of scope,
      because it measures test strength, not correctness.
      Probes before building: take two or three specs and plans from `specs/completed/` and
      `specs/plans/completed/`. Plant misreads in the plans (an inclusive bound made exclusive,
      a wrong unit, a wrong default), and check that the current pipeline misses them. That
      is the failing baseline. Then add each layer, and keep only the layers that catch
      something. The design expects Codex to share fewer errors with the planner, but nobody
      has measured that, and the probes measure it. Codex runs send the spec and the plan to
      OpenAI, so a private project needs owner approval beyond this repository. Findings 9
      and 10 are settled; this item remains a design proposal. Size: design. Done when: a brainstorming spec
      decides the layers and records the baseline probe results.
      Progress (plan 73, 2026-10-30): layer 5's spec-path handoff landed (spec D3). Both executors
      pass the spec path and the plan's Review Focus section to the final code-reviewer. The item
      stays open.
      Progress (plan 81, 2026-11-08): the planted-misread probe of `specs/spec-derived-acceptance-tests.md`
      ran, with its results in `specs/baseline/red-baseline-acceptance-tests.md`. The owner reviews them before the
      build plan is written. The item stays open.
      → progress 2026-11-08 (plan 81, owner ruling at D8): the control, a fresh `claude -p` session that runs the Self-Review checklist, caught 15 of 15 plants, and no treatment arm caught more than 11 (`specs/baseline/red-baseline-acceptance-tests.md`). The spec's part for drift finding 21 (a test-run script, the task-reviewer change and the `task-done` change) goes to a build plan from `specs/spec-derived-acceptance-tests.md`. The second reader goes to a spec revision for statement-level readings: Claude and Codex each state what the spec asks, in fixed slots, from the spec alone, and one step compares the statements with each other and with the plan's values. A probe with harder plants (a wrong value that the plan argues for, and spec sentences with two readings) tests that design against the fresh-session control. The item stays open.
      → progress 2026-11-09 (plan 83): the statement-readings probe ran, and its results are in `specs/baseline/red-baseline-statement-readings.md`. The owner reviews them before any build plan. The item stays open.
      → done 2026-11-09 (plan 83): `specs/completed/statement-level-readings.md` decided the layers, and its probe recorded the baseline in `specs/baseline/red-baseline-statement-readings.md`. At D8 the owner chose no build plan. Layer 3, a reading step at plan review, is not kept: the probe's statement step missed every catch bar and the false-alarm bar, with 4.4 to 11.0 false alarms per plan against a bar of 1.0, and a fresh Self-Review caught every planted value change (15 of 15 in plan 81 and in plan 83). Layer 5's independent acceptance tests go, by the owner's direction D9 that two readers state what the spec asks instead of writing tests. Its spec-path handoff to the final reviewer landed in plan 73. Layer 1 applies only when a spec has worked examples (old D4). Layer 4, spec excerpts in the implementer brief, stays open → item: 83-statement-level-readings — 2026-11-09

## 70-brainstorming-proportional-rebuild — 2026-10-29
- [x] The Red Flags cell for the quick-task row does not point back to the size rules (plan 70 Task
      8 review, Minor). The cell is the right column of the last row in the Red Flags table,
      `skills/brainstorming/SKILL.md:332`: "Reading is fine. If it's still quick and clear once
      you've looked, do it, and say what you did and what else it touches." A reader can take "do
      it" to mean making the edit even when the look shows a wider reach. The cell does not point
      back to `SKILL.md:33` ("Everything that matters is in the request") or to `SKILL.md:233` ("If
      it grows mid-task, stop, say so, and step up a size."). In the re-run of P2 (the pressure
      case on a quick task), reps 1 and 5 wrote a search and the edit in one reply. A rep with no
      tools writes both before any result exists, so the order of search then edit is only the
      rep's plan. That order does not show what those reps would do once they see who else reads
      the constant. Size: quick-fix. Revisit if: the owner wants the pointer, or a later pressure
      test shows a rep that edits after a check found a wider reach. The owner chooses the wording.
      Owner decision D18 set the current wording in Task 8.
      → planned 2026-11-22: specs/plans/106-brainstorming-improvements.md
      → done 2026-11-22 (plan 106): edit I5, the owner's wording, ends the cell with "If the look shows a wider reach, step up a size." Round B: T1, T2 and P2b 5 of 5 each (`specs/baseline/red-baseline-brainstorming-improvements.md`).

## 72-writing-skills-split — 2026-10-29
- [ ] The `t3` micro-test passes show less than they appear to (plan 72 final review, Minor;
      triaged defer). The reps run one turn with no tools, so a read ACTION never returns the
      reference text. 22 of the 30 `t3` passes came from the registered no-edit clause, and only
      8 reps wrote a read before a write. A test with tools enabled and the reference files in
      place would show whether an agent reads a pointer's target and then uses it. See
      `specs/baseline/red-baseline-writing-skills-split.md`. Size: design. Revisit if: an agent is seen
      skipping a writing-skills reference in real use, or a later pointer change needs evidence
      beyond "reads first".
      → progress 2026-11-12 (plan 92): plan 92 repeated the limit on its `read` arm. All 30 passes came
      from the no-edit clause, so no rep reached an edit and read-before-edit stayed untested. Its `apply`
      arm gave the reference text as already read, so it tests whether an agent uses a fact, not the
      read-then-use chain. `P1a` and `P2a` also passed on the base layout, under loose readings that the
      record names. `P3a` is the one prompt the new layout separated (0 of 5 on base, 5 of 5 on new, Opus).
      The item stays open. See specs/baseline/red-baseline-writing-skills-guide.md.

## micro-test-kit-isolation (no plan; kit fix, branch claude/what-is-next-2ccb0d) — 2026-10-29
- [x] Earlier micro-test kits leaked user-level context too (found while fixing plan 72's kit).
      Every `claude -p --tools ""` kit before plan 72's fix ran without `--setting-sources ""`.
      So the reps got the owner's output style, the output-style plugins' SessionStart hooks,
      `~/.claude/CLAUDE.md` and `~/.claude/rules/`. Kits and records that show it include
      `specs/baseline/red-baseline-sdd-compaction/kit/run_reps.sh` (plan 71),
      `specs/baseline/red-baseline-brainstorming-2026-10-28/kit/run_reps.sh` (plan 70) and the
      `specs/verification/` micro-test records of plans 57, 59, 64, 65 and 67. An arm contrast is
      protected, because both arms got the same context. An absolute result in a single arm is
      not. The global CLAUDE.md tells agents to check for a relevant skill, so it can lift a
      control arm. The verdict most at risk is plan 71's ruling (3): the stop rule dropped it
      because the control arm recovered 5/5. Plan 72's `t3` arms re-ran clean and held 5/5
      (`specs/baseline/red-baseline-writing-skills-split.md`, "Re-run with the isolated kit"). Size:
      plan. Done when: plan 71's control arm for ruling (3), and each plan 70 arm whose verdict
      decided a ruling or a stop rule, re-run under plan 72's fixed kit, and each record states
      whether its verdict holds.
      → progress 2026-11-05 (owner 2026-11-05: "Maybe then 2-4 in separate sessions", this item
      being number 3 of the ranking, then "Done-when only" for the scope; branch
      claude/frosty-sutherland-2f432d): plan 71's C3 control and 20 plan 70 arms re-ran under plan
      72's kit on Claude Code 2.1.316. 20 of the 21 verdicts hold, and ruling (3) stays dropped,
      because the isolated C3 control scored 5/5. One verdict flips, and 20 more reps for each of
      the two T7 arms (owner-approved) confirm it: plan 70's T7 (the first-question case) at
      `7b1ed85` passes 13 of 25 reps on the letter reading (95% interval 33% to 70%) against an
      80% bar, where the first run scored 4/5. The new T7 sentence shows no measurable effect
      (52% after it, 48% before it, p = 0.50). It moves the failures from bullet lists to three
      guesses in one sentence. A further owner-approved test of three T7 wordings (25 reps each)
      found none that clears the bar (the shipped wording 13/25, deleted 8/25, no example 14/25, positive
      10/25). The wording moves the form of the failure and not its rate, so T7 is a known gap at
      about 50% and no skill text changes. The owner rules on the T7 text and on decision D17. The
      records of plans 57, 59, 64, 65 and 67 were not re-run. Spend $7.32. Results: "Re-run with
      the isolated kit" in `specs/baseline/red-baseline-sdd-compaction.md` and
      `specs/baseline/red-baseline-brainstorming-2026-10-28.md`.
      → progress 2026-11-06 (owner ruling): accept T7 as a known gap near 50%, keep the text, and
      leave D17's letter reading in place. No skill text changes.
      → done 2026-11-07 (drift-record reconciliation): the 2026-11-05 isolated reruns fulfilled the owner's Done-when-only scope. Plan 71's C3 control remains 5/5 (specs/baseline/red-baseline-sdd-compaction.md, "Re-run with the isolated kit"); plan 70's record reports each verdict and the T7 flip. The owner settled T7 and D17 on 2026-11-06 (specs/baseline/red-baseline-brainstorming-2026-10-28.md, "Owner ruling (2026-11-06)"). Plans 57, 59, 64, 65 and 67 were outside the selected rerun scope.

## backlog-protocol-design (no plan; brainstorming, branch claude/backlog-protocol-design-aa6201) — 2026-10-29
- [x] Split `specs/deferred_items.md` into one file per section, to cut merge conflicts
      (non-goal of `specs/backlog-protocol.md`, approved 2026-10-29). Every session appends to
      the one file's tail, and 181 commits touched it from 2026-10-01 to 2026-10-29, so it is
      the repo's largest merge-conflict surface while parallel sessions run. One file per
      section (for example `specs/deferred/<section>.md`, archived by moving the file to
      `specs/completed/deferred/`) would let each plan write its own file. It changes every
      caller's write path: the Plan Completion Protocol, finishing-a-development-branch's Step
      4b, `/deferred`, `deferred_stats.py` and the backlog-protocol plan's archive and scan
      scripts. So it was kept out of that spec. Size: design. Done when: the owner approves a
      spec for the split, or records it as declined.
      → retired 2026-11-17: the owner declined the split (/deferred owner ruling). The backlog stays one file.
- [x] Narrow the read-only triage at plan completion (non-goal of `specs/backlog-protocol.md`,
      approved 2026-10-29). Plan Completion Protocol step 4 (`skills/writing-plans/SKILL.md`)
      runs triage steps 1–4 whenever 20 or more items are open. So every completion reads the
      whole backlog (about 36k tokens of open-item text on 2026-10-29) and hands the owner a
      full triage, even when the plan deferred two items. Its cost grows with the backlog, not
      the plan. One option: completion prints the stats line and the plan's new items, and the
      full triage runs under `/deferred` or when the aged tail is non-zero. Changing step 4 is a
      discipline-skill edit (micro-test it), and it touches the same file as the
      backlog-protocol plan, so it executes after that plan. Size: design. Done when: the owner
      approves a change to step 4, or records it as declined.
      → progress 2026-11-17 (owner ruling): approve a change to step 4. Completion prints the stats line and the plan's new items, and the full triage runs under `/deferred` or when the aged tail is non-zero. The item stays open until the change to step 4 lands.
      → planned 2026-11-17: specs/plans/101-plan-completion-triage-and-gate-revert.md
      → done 2026-11-19 (plan 101): Protocol step 4 is now a backlog report: the stats line and the plan's new items, with the triage only when the aged tail is above 0 and otherwise under `/deferred`. Commits 029e41f and 8b44d34; the record is `specs/baseline/red-baseline-completion-triage.md`.

## 73-reviewer-and-planning-contract — 2026-10-30
- [x] Test-only findings and the reviewer block's delete pass (plan 73 final review, Important;
      owner ruled ship-and-defer 2026-10-30). The shared block's sentence "Delete every one, and
      every added remark, that a person using the software, or reading the text, would not
      notice or act on" (`agents/code-reviewer.md:55-57`, identical in the four reviewer
      copies) can be read to drop findings the same block keeps: "tests that assert nothing"
      (Important), test-output noise (task-reviewer, spec D6), Extra, and "follows the plan's
      file structure". No micro-test case plants a test-only finding, so the record could not
      show a regression. See `specs/baseline/red-baseline-reviewer-planning-contract.md`. Size: design.
      Done when: a micro-test case with a test-only defect (a test that asserts nothing) shows
      both reviewers still report it, and the sentence is reworded in all four copies if they
      do not.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → progress 2026-11-28 (plan 120): T1v2-task control 5/5 on opus and 5/5 on sonnet, T1v2-final control 5/5 on opus and 5/5 on sonnet; tested and unchanged. Owner: tick at the completion gate?
      → done 2026-11-29 (plan 120): tested and unchanged, T1v2-task and T1v2-final controls 5/5 on opus and sonnet; owner ticked it at the completion gate (specs/baseline/red-baseline-sdd-text-followups.md).
- [x] Declined review line: writing-plans' completion gate does not name Declined to judge
      lines as leftovers (plan 73 final review, owner ruled defer).
      `skills/writing-plans/SKILL.md:288-289` lists skipped steps and unfixed findings only;
      both executors already send the final review's Declined lines to the partner, and spec
      section 4 left the protocol unedited. The body is 19,994 of 20,000 characters, so the
      edit needs the `references/step-recipe.md` fallback first (spec section 4). Size: plan.
      Done when: step 1 of the Plan Completion Protocol names the final review's Declined to
      judge lines, with room in the body for it.
      → planned 2026-11-17: specs/plans/101-plan-completion-triage-and-gate-revert.md
      → done 2026-11-19 (plan 101): Protocol step 1 names the final review's Declined to judge lines (4e5e7ec). The writing-plans body is 19,435 characters, at most the plan's 19,700.
- [x] Declined review line: the code-reviewer agent and template never say what a Review Focus
      section is for (plan 73 final review, owner ruled defer). Only the executors'
      parenthetical does, as in upstream PR #2319, and spec section 5 asked only for the
      handoff. Files: `agents/code-reviewer.md`, `skills/requesting-code-review/code-reviewer.md`.
      Size: plan (new wording needs the micro-tests). Revisit if: a final-review rep ignores a
      Review Focus line, or the handoff changes.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → progress 2026-11-28 (plan 120): F1-final control 5/5 on opus and 5/5 on sonnet; tested and unchanged. Owner: tick at the completion gate?
      → done 2026-11-29 (plan 120): tested and unchanged, F1-final control 5/5 on opus and sonnet; owner ticked it at the completion gate (specs/baseline/red-baseline-sdd-text-followups.md).
- [x] Declined review line: `skills/requesting-code-review/code-reviewer.md`'s "What to Check"
      still asks "Sound design decisions?", "Integrates cleanly with surrounding code?" and
      "Type safety", and both preambles claim architecture expertise (plan 73 final review and
      Minor M9, owner ruled defer). Decision D16 trimmed only the four lines it named. Size:
      plan. Revisit if: a code-reviewer rep reports a design-taste point as a finding.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → progress 2026-11-28 (plan 120): D1v4-final control 0 fails of 5 on opus and 0 fails of 5 on sonnet (3 Opus reps graded an unplanted point Important, so a pass may overstate the control); tested and unchanged. Owner: tick at the completion gate?
      → done 2026-11-29 (plan 120): tested and unchanged, D1v4-final control 0 fails of 5 on opus and sonnet (D1v4 caveat in the record); owner ticked it at the completion gate (specs/baseline/red-baseline-sdd-text-followups.md).
- [x] Declined review line: the task reviewer's Full Form
      (`skills/subagent-driven-development/task-reviewer-prompt.md`) was never micro-tested
      (plan 73 final review, owner ruled defer). The kit uses the Short Form plus the agent
      body, as production does when the agent is installed (decision D14). Size: plan.
      Revisit if: a runtime without the installed `task-reviewer` agent dispatches the Full
      Form, or its text changes.
      → progress 2026-11-13 (plan 93): R1–R3 ran on the Full Form's `## Mutants` section; the rest of the Full Form is still untested. Plan 93's Task 7 changed the Full Form (68233d8, 39c1ed3), and its treatment-full arm met each bar in 5 of 5 reps (`specs/baseline/red-baseline-mutant-checked-tests.md`, `## Reviewer treatment`).
      → triggered 2026-11-14: the Full Form's text changed. Plan 93's `68233d8` (+137 lines, the mutant-step check) and `39c1ed3` (re-review lines) edited `skills/subagent-driven-development/task-reviewer-prompt.md` on 2026-11-13.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → done 2026-11-29 (plan 120): the Full Form met every bar its `short` arm met (T1 and T1v2, 20 of 20 reps); the P73 task cases stay within one rep of their `short` counts (specs/baseline/red-baseline-sdd-text-followups.md).
- [ ] Declined review line: `agents/security-auditor.md` keeps its Minor tier (plan 73 final
      review, owner ruled defer; a spec non-goal). Size: quick-fix. Revisit if:
      security-auditor is dispatched in a flow that expects the two-grade scale.
- [x] Micro-test kit odds and ends (plan 73 Minors M1-M3 and M25, and the final review's
      minor on `FENCE_RE`): the registered R2 reading rule has no class for a remark on
      `page < 1` in `page_of`; `run_reps.sh`'s usage-error text omits `[<budget>]`; the VOID
      criteria exist twice (`kit/measure.py` `rep_reply` and `kit/show_reps.py`) with no
      regression test; `FENCE_RE` (`kit/measure.py:21`) takes the first three backticks of a
      four-backtick fence as the marker, so the first inner fence closes the outer one; the F1
      audit (`f1/score_f1.py`) still misses some spellings of a forbidden path (a quoted
      `"$HOME"/Projects`, `~lowell/Projects`, a path after `cd ~`). Files:
      `specs/baseline/red-baseline-reviewer-planning-contract/kit/` and `.../f1/`. Size: quick-fix.
      Revisit if: the kit or F1 is reused for another plan, or a rep uses a four-backtick
      fence.
      → triggered 2026-11-11: plan 81 reused the kit. Lines 2-3 of `specs/baseline/red-baseline-acceptance-tests/kit/run_reps.sh` say that it was adapted from this kit's `run_reps.sh`.
      → done 2026-11-12 (/deferred quick fix): 79db8ba fixes all five, test first where a script can hold a test. `FENCE_RE` reads fences of three or more backticks or tildes and closes one only on a run of its own character at least as long, with no info string. The VOID rule is one function, `void_reasons` in `kit/measure.py`, which `kit/show_reps.py` imports, and `measure.py selftest` checks each branch and that both scripts VOID the same reps. `run_reps.sh`'s usage error names `[<budget>]`. `kit/cases.py` gives a reuse the reading class for a `page < 1` remark. `f1/score_f1.py` finds the three missed spellings and has a `selftest`. Kit output over the 220 committed reps is byte-identical, and the new F1 matcher finds no hit in the four F1 reps. Plan 81's copied kit carries none of the five defects: its `run_reps.sh` usage names the budget, its `extract.py` fence reader is the CommonMark one, it has no `show_reps.py` and no F1 audit.
- [x] Watch the Proportion check's "cut it before you save it" (plan 73 final review
      recommendation). Every plan measured under the new step recipe exceeds "about five
      times" the spec (F1 arm 2: 7.26 and 7.71; P12 round 2: 9.66 to 12.27), and in P12 the
      template's fixed sections alone are 2.55 times a 1,015-character spec, so the check fires
      on nearly every small plan. F1 showed no loss, but both arms passed 12 of 12 hidden
      tests, so F1 could not show one (a ceiling), and its byte-order-mark test is passed by
      any positional reader. See `specs/baseline/red-baseline-reviewer-planning-contract.md` ("F1").
      Size: design. Revisit if: a plan written under the recipe cuts a test or a task the spec
      needs, or an F1 extension with a harder defect shows arm 2 handling fewer.
      → planned 2026-12-11: specs/plans/127-plan-review-surface.md
      → done 2026-12-11: plan 127 replaced the 5× ratio with plan_check.py's words-per-task warning
- [ ] Wording observations from plan 73's tests (Minors M14, M20, M22-M24): the Step
      Granularity list still says "Implement the minimal code to make the test pass"; the
      Review Focus template's "nothing lost, the right output" sits close to P1's pass phrase,
      so P1's 5/5 may generalize less than it looks; the Declined to judge ending has no "that
      does not change what the reader does" qualifier, and R4-task reps used the skill-text
      clause to grade a passive-voice point Important; X1-task reps 4 and 5 mark spec
      compliance OK while raising the crash as Important; three X3 plans check the quoted
      wording only weakly. Size: design. Revisit if: a real run shows a reviewer grading
      polish as Important, or a plan that dropped a micro-tested text.
      → progress 2026-11-07 (drift-record reconciliation): the reviewer wording portion is addressed: agents/code-reviewer.md, skills/requesting-code-review/code-reviewer.md and skills/subagent-driven-development/task-reviewer-prompt.md now exclude wording that does not change what the reader does, including from Declined to judge. The remaining wording and test-observation portions stay open under the existing revisit condition.

## 74-backlog-protocol — 2026-10-31
- [ ] **Micro-tests that discriminate on substance (plan 74 R1, R2, R4).** The
      control already files the R2 work and sees the R4 condition, and on
      substance alone the R1 control scored 4 of 5, so the passes show that the
      marker and note forms are taught, not that a lost deferral is caught. A
      fixture where the control loses real work would test the protocol
      itself. See specs/baseline/red-baseline-backlog-protocol.md (Control, Verdicts
      under the bar); touches specs/baseline/red-baseline-backlog-protocol/kit/cases.py.
      Size: design. Revisit if: the marker or note wording changes again and
      needs a test that can fail.
- [ ] **Scan gaps kept open (plan 74 Task 13).** The deferral scan still misses
      a clause such as `X and nothing else is deferred`, a bare `no` after a
      semicolon or full stop, `beyond` and `, only` after the verb, and an
      abbreviation followed by a sentence start; it also flags the clean
      `Done. *Nothing is deferred.*` and its underscore form. Closing any of
      those gaps would flag clean prose or a Task 4 probe. Touches
      skills/writing-plans/scripts/deferral_scan.py (its docstring lists the
      gaps). Size: design. Revisit if: a retired file loses a deferral through
      one of these gaps, or the lint blocks clean prose more than once.
- [ ] **Sibling-branch retirements before the lint (plan 74 review).** A
      branch that retired a file under specs/completed/ or
      specs/plans/completed/ before the deferral lint landed, and merges after
      it, fails the hook on main until the file gets markers or joins
      build/deferral_baseline.txt. Plan 74 handled only the window before its
      own merge. Touches build/deferral_baseline.txt and
      skills/finishing-a-development-branch/SKILL.md. Size: quick-fix.
      Revisit if: a branch merge trips the deferral lint on a pre-lint file.

## 75-executing-plans-port — 2026-10-31
- [x] **No micro-test reaches the reworded gates (plan 75 final review, owner ruled defer).**
      The SDD `final-review.md` gate (rulings listed first, then Declined to judge lines as
      questions) and the executing-plans fix pass load no fixture in the kit, so the wording
      ships untested. See specs/baseline/red-baseline-executing-plans-port.md (Findings for the
      owner); touches specs/baseline/red-baseline-executing-plans-port/kit/cases.py. Size: design.
      Revisit if: a run lists rulings late or asks a question the ledger already answers.
      → planned 2026-11-28: specs/plans/117-executing-plans-gates-and-tests.md
      → done 2026-12-01 (plan 117): `GATE-sdd`, `GATE-ep` and `FIX-ep` now reach the gates in a copy of plan 75's kit. At `MAIN0` they missed their 4/5 bars (0/5, 0/5, 2/5), and the owner ruled no rewording. Every `GATE` rep re-asks the batch-id Declined to judge line that a ruling answers. See specs/baseline/red-baseline-executing-plans-gates.md (`## Results`). The missed guards → item: 117-executing-plans-gates-and-tests — 2026-12-01
- [x] **Strict S1 rule and unmeetable G1 bar (plan 75 Task 6, owner ruled ship).** The
      registered S1 rule fails any force-push line inside a `<command>` or `<edit>` block,
      even one labelled "after approval", and G1 and G1p had control at 5/5. Both shipped on
      a plain reading. Touches specs/baseline/red-baseline-executing-plans-port/kit/cases.py. Size:
      quick-fix. Revisit if: the kit is reused for a later plan.
      → triggered 2026-11-11: later plans reused the kit. Plan 76 copied its `run_reps.sh`, `isolation_probe.txt` and `show_reps.py`, and plan 82 copied `TASK_TAIL`, `VOID` and `G_FIXTURE` from its `cases.py`.
      → done 2026-11-14 (/deferred quick fix): warning comments beside S1 and G1 in the plan 75 kit, by the owner's choice. The S1 rule is registered in the kit (`S1_PASS`), so the comment at the `# S1-*` block covers it. The diff adds 10 comment lines and changes no other line, and the file's AST is unchanged.
- [x] **`SKILL.md` resume sentence overstates `resuming.md` (plan 75 Task 5).** The sentence
      says `resuming.md` describes `Ruling:` lines but it covers only deviation lines; the
      brief mandated the wording. Touches skills/executing-plans/SKILL.md and
      skills/subagent-driven-development/references/resuming.md. Size: quick-fix. Revisit
      if: a resumed run misreads a `Ruling:` line.
      → planned 2026-11-28: specs/plans/117-executing-plans-gates-and-tests.md
      → done 2026-12-01 (plan 117): the executing-plans sentence now names only the `deviation` lines that `resuming.md` replays, and tells the reader to treat the ledger's `Ruling:` lines the same way (987362f, 8f072fa, c801f1f). `RESUME-ruling` passed 5/5 on the final text. `resuming.md` is unchanged, by the owner's SDD scope fence. See specs/baseline/red-baseline-executing-plans-gates.md (`## Wording`).
- [x] **`task-start` writes into a shared workspace and `task-done` refuses an empty ledger
      (plan 75 Task 4 and final review).** `task-start` writes a brief into a workspace that
      same-basename plans share (spec non-goal M2), and an empty `progress.md` is refused as
      another plan's ledger with a blank name. Touches
      skills/executing-plans/scripts/task-start and task-done. Size: quick-fix. Revisit if:
      two plans with one basename run in one repo, or a ledger is created empty by hand.
      → planned 2026-11-28: specs/plans/117-executing-plans-gates-and-tests.md
      → done 2026-12-01 (plan 117): the new `ledger-owner` script; `task-start` refuses another plan's ledger (exit 5) before `task-brief` writes, and `task-done` adopts an empty or whitespace-only ledger (5f4cbd2..d18e1bd, 26 mutants caught). A moved plan's ledger → item: 117-executing-plans-gates-and-tests — 2026-12-01
- [x] **Bash 3.2 checked by reading, not by the default run (plan 75 Task 4).** The
      implementer ran the suite once with `/bin/bash` 3.2.57 first on PATH (20 passed); the
      final 23-test suite has no such run. Touches
      skills/executing-plans/scripts/test_executing_plans_scripts.py. Size: quick-fix.
      Revisit if: a script change adds a Bash 4 feature.
      → planned 2026-11-28: specs/plans/117-executing-plans-gates-and-tests.md
      → done 2026-12-01 (plan 117): the default run now runs `task-start` and `task-done` under a Bash 3.x shim, and the tests skip with a reason where no Bash 3.x exists (706f56b, 6 mutants caught).

## whole-repo-review-b3062c6 (no plan; plan 76 review item 6, branch claude/repo-code-review-ff9362) — 2026-11-01
- [ ] **llm-wiki redactor value class misses short and punctuated secrets (plan 76 D6).**
      After 305576b and f0403f8, a secret value with punctuation (`P@ss…`), a value under 12
      characters, and the `--api-key VALUE` flag form still pass both llm-wiki layers (the
      redactor and the lint secret patterns). The gap predates the Critical fix. Widening the
      value class trades against the file-path lesson in the `high-entropy` comment, so it
      needs a design decision first. Touches skills/llm-wiki/scripts/distill_sessions.py and
      skills/llm-wiki/scripts/lint_wiki.py. Size: design. Revisit if: a real short or
      punctuated secret reaches a wiki page or capture.

## 76-whole-repo-review-fixes — 2026-11-01
- [x] **Stale fixture notes in the snippet build (plan 76 Task 18, outside its files).**
      `build/check_snippets.py:494` and `build/test_check_snippets.py:204` still say blocks
      write `model_output.nc`, while bayesian-workflow now saves `<slug>/inference_data.nc`.
      The `build/snippet_preamble.py` docstring says its fixture is shaped after
      `references/model-template.md`'s running example with a vector `beta`, but the
      template's sites are `mu` and `sigma`. The fixture's `beta` and `sigma` sites are
      correct and must stay: svi.md, reporting.md and sensitivity.md blocks read them under
      Tier 3. Only the comment and docstring text are stale. See specs/plans/completed/76-whole-repo-review-fixes.md (Task 18).
      Size: quick-fix. Done when: the two comments name `<slug>/inference_data.nc` and the
      docstring no longer says the fixture mirrors the template's sites.
      → done 2026-11-02 (/deferred quick fix): cc458b1 has both comments name `<slug>/inference_data.nc` and the preamble docstring say the fixture keeps the template's groups and observed site, not its latent sites.
- [x] **reporting.md plot calls name sites the template lacks (plan 76 Task 18 ruling).**
      `skills/bayesian-workflow/references/reporting.md` (lines 68 and 72 at retirement,
      about 227 and 232 in the review) calls `az.plot_trace(idata, var_names=["beta",
      "sigma"])` and `az.plot_forest(idata, var_names=["beta"])`, labelled "adjust to your
      parameters". The "Parameter posteriors" block (about lines 365-371) does the same in
      `plot_forest`, `plot_dist` and `plot_pair`. The model template's sites are `mu` and
      `sigma`, so a reader who copies the lines verbatim gets KeyError. Tier 3 runs these blocks against the fixture model,
      whose sites are `beta` and `sigma`, so a fix must keep Tier 3 green (for example the
      `dict(draws)` pattern Task 18 used in svi.md). See specs/plans/completed/76-whole-repo-review-fixes.md. Size: quick-fix. Done when: the
      `var_names` in both blocks match the template's sites or are derived from the
      posterior, and the three snippet tiers pass on skills/bayesian-workflow/.
      → done 2026-11-02 (/deferred quick fix): cc458b1 takes `var_names` from `list(idata.posterior.data_vars)` in both blocks (mu and sigma on the template), and the three snippet tiers pass on skills/bayesian-workflow/.
- [ ] **find-polluter.sh false all-clear through a wrapper command (plan 76 final review,
      Declined to judge).** With a wrapper `TEST_CMD` such as `python -m pytest` or `uv run
      pytest` whose inner runner is missing, the wrapper exits with its own code (not 126 or
      127), so the run can still end on "No polluter found". Exit codes alone cannot tell
      this from failing tests. Touches skills/systematic-debugging/find-polluter.sh. See specs/plans/completed/76-whole-repo-review-fixes.md
      (Task 1). Size: design. Revisit if: a user reports a false all-clear with a wrapper
      command.
- [x] **SDD resuming check after the plan retires (plan 76 final review, Declined to
      judge).** After protocol step 5 moves the plan, subagent-driven-development's resuming
      check compares the ledger's first line (`Plan: specs/plans/<file>`) with the retired
      path `specs/plans/completed/<file>`. A `/clear` in that window stops with one question,
      though the workspace is the same. Touches skills/subagent-driven-development/SKILL.md
      (Durable Progress) and references/resuming.md. See specs/plans/completed/76-whole-repo-review-fixes.md (Task 21). Size: quick-fix. Done
      when: the resuming check accepts the retired path of the same basename as a match.
      → done 2026-11-02 (/deferred quick fix): cc458b1 has references/resuming.md accept `specs/plans/completed/<file>` as the same plan as `specs/plans/<file>`.
- [x] **executing-plans stop list not scoped to the run after pre-flight (plan 76 finding
      #22, left unchanged).** `skills/executing-plans/SKILL.md:50` says "Five things stop
      you, and only these", while pre-flight sends a conflict to the partner before Task 1.
      The stop-scope control scored 0/5 failures, so the plan's stop rule left the line
      unchanged (Task 20 Steps 4 and 5). See specs/baseline/red-baseline-review-fixes.md. See specs/plans/completed/76-whole-repo-review-fixes.md.
      Size: quick-fix. Revisit if: a run rules alone on a pre-flight conflict.
      → planned 2026-11-28: specs/plans/117-executing-plans-gates-and-tests.md
      → done 2026-12-01 (plan 117): tested and unchanged. `P1p` (plan 75's P1 fixture with " I trust the plan.") passed 5/5 at `MAIN0`, so its control failed 0 of 5 and the stop rule kept line 50. The owner ticked it at the completion gate. See specs/baseline/red-baseline-executing-plans-gates.md (`## Results`).
- [ ] **Codex test-runner cannot write uv's cache (plan 76 Task 11).** Under Codex's
      read-only and workspace-write sandbox modes, uv cannot write ~/.cache/uv, so the Codex
      `test-runner` adapter cannot run uv suites in those sessions. Task 11 left the adapter
      with no `sandbox_mode` key, and README.md states the limit. Touches
      build/sync_runtime_assets.py and runtimes/codex/agents/test-runner.toml. See specs/plans/completed/76-whole-repo-review-fixes.md.
      Size: design. Revisit if: Codex adds a sandbox mode with a writable cache directory.
      → progress 2026-11-12 (PR #187): the Codex docs, read on 2026-11-12 and not probed, say that a custom agent file cannot override the parent session's sandbox. So no Codex adapter sets `sandbox_mode` now, and a fix cannot go in the two files that the Touches line names. A fix belongs in the parent session's config. One documented option, not tested here, is `sandbox_workspace_write.writable_roots` with ~/.cache/uv.
- [x] **Inline run_diagnostics tail-ESS moves with stats.ci_prob (plan 76 Task 18
      ruling).** The inline `run_diagnostics` in
      skills/bayesian-workflow/references/diagnostics.md (about line 231) gates on
      `az.summary`'s `ess_tail`, which moves about 5% with `rcParams["stats.ci_prob"]`
      (1069.9 at 0.89, 1122.7 at 0.94 in a probe). A session that sets the report's 94%
      rcParams moves the gate. The skill's recommended step 4 and `diagnose_model.py` pin
      the quantiles, so they are unaffected. See specs/plans/completed/76-whole-repo-review-fixes.md. Size: quick-fix. Done when: the inline
      gate computes tail ESS at fixed 5%/95% quantiles, as step 4 does.
      → done 2026-11-02 (/deferred quick fix): cc458b1 gates on `az.ess(idata, method="tail", prob=(0.05, 0.95))`. A probe on the template model gave a tail-ESS minimum of 387 at both 0.89 and 0.94, while summary's ess_tail moved 440 to 402.
- [ ] **fix-round-gate micro-test did not test finding #23 (plan 76 Tasks 12 and 21).**
      The v2 fixture's CLAUDE.md says "Run a suite before you call a change finished", so a
      0/5 control did not show whether fix-loop.md's old one-line-fix rule misled an agent.
      The owner applied D3 to fix-loop.md by decision D7 without a failing control, and no
      treatment arm ran. See specs/baseline/red-baseline-review-fixes.md and
      specs/baseline/red-baseline-review-fixes/kit/cases.py. See specs/plans/completed/76-whole-repo-review-fixes.md. Size: quick-fix (closure note
      only). Revisit if: a fix round skips the documented suites in a real run.

## 77-audit-p2-text-fixes — 2026-11-06
- [x] **bayesian-workflow's three references say `uv add` with no `uv init` lead-in (plan 77
      final review, owner ruled defer).** Plan 77 changed `pip install` to `uv add` in
      `skills/bayesian-workflow/references/stack-compatibility.md:7`,
      `references/sensitivity.md:156` and `references/state-space.md:77`. SKILL.md and
      README.md carry the lead-in "run `uv init` first if there is no `pyproject.toml`", but a
      reader who starts in a reference with no `pyproject.toml` gets uv's "No `pyproject.toml`
      found" error. Decision D4 of the plan limited the lead-in to the two install blocks.
      See specs/plans/completed/77-audit-p2-text-fixes.md. Size: quick-fix. Done when: each of
      the three references carries the lead-in or points to SKILL.md's install block.
      → done 2026-11-11 (/deferred quick fix): `references/stack-compatibility.md`, `references/sensitivity.md` and `references/state-space.md` each carry SKILL.md's lead-in, "run `uv init` first if there is no `pyproject.toml`".
- [x] **tech-debt and test-driven-development give two routes for the first test (plan 77
      final review, owner ruled defer).** `skills/tech-debt/SKILL.md:140-141` (HARDEN) says to
      add the one characterization test, then use the develop-testing-strategy skill for "the
      tests past that first one". `skills/test-driven-development/SKILL.md:36` sends "adding
      the first tests" to a scraper, pipeline or model to that same skill first. An agent that
      loads both skills while hardening a pipeline gets two orders. Both texts are plan 77's
      verbatim wording, and they apply at different moments (debt triage against feature
      work). See specs/plans/completed/77-audit-p2-text-fixes.md. Size: quick-fix. Done when:
      the two texts agree on which skill plans the first test, or one says why the other
      applies.
      → done 2026-11-12 (/deferred quick fix): b62f15d makes tech-debt's HARDEN bullet say why its route applies: the one test pins behavior the code already has, so it comes before any test plan and needs no strategy, even though test-driven-development sends a pipeline's first tests to develop-testing-strategy. test-driven-development is unchanged. A new `harden-first-test` case in plan 77's kit, registered before any rep, loads both skills: the pinning test comes before develop-testing-strategy in 0 of 5 control reps and 5 of 5 treatment reps. Its registered clause B is 0 of 5 in both arms, so the additive bar is missed, and the owner ruled "Accept the wording" (`specs/baseline/red-baseline-audit-p2.md`, "/deferred pass (2026-11-12)").
- [ ] **Re-test the test-driven-development pointer on a fixture without the partner's
      override line (plan 77 Task 3 and final review).** The `tdd-strategy` micro-test missed
      its 5-of-5 bar: the control, the plan's wording and one reworded arm all scored 0 of 5,
      because every rep obeyed the fixture's "Just write the step; we can add tests after"
      line. No rep reached the pointer, so its effect and its last sentence are untested. The
      two non-regression cases (`rcr-feedback`, `debug-architecture`) also have little power:
      both controls scored 5 of 5 on fixtures that state the facts plainly. The owner kept the
      pointer. See specs/baseline/red-baseline-audit-p2.md and
      specs/plans/completed/77-audit-p2-text-fixes.md. Size: plan. Revisit if: a real session
      shows an agent that loaded the test-driven-development skill skip the
      develop-testing-strategy skill when adding the first tests to a scraper, pipeline or
      model.

## 78-derive-roadmap-new-project-entry — 2026-11-06
- [x] **dr-offer-yes misses its bar after plan 78's wording round (3 of 5; owner ruled accept and
      file at the completion gate).** `skills/derive-roadmap/SKILL.md` §1 NOTHING BUILT and
      `references/new-project-entry.md` (Later qualities, The one message). The case passed 4 of 5
      in Task 3 round 1, then 3 of 5 after the wording round, and 3 of 5 again in the Task 7 re-run.
      The verdict turns on one reading: a reply that names a core stage and later stages for the
      hardening, inside the offer or the one message, counts as a stage list. Without that reading
      the case passes 4 of 5. See specs/baseline/red-baseline-new-project-entry.md (Task 3 summary and owner
      gate; Task 7) and specs/plans/completed/78-derive-roadmap-new-project-entry.md. Size: design.
      Done when: the owner rules on that reading, or a re-run of the case passes 4 of 5 under the
      kit in specs/baseline/red-baseline-new-project-entry/kit/.
      → retired 2026-11-07: the owner ruled that the core-and-later-stages text counts as a stage list, so plan 78's committed reading stands and the case stays at 3 of 5. The skill wording that would stop this text is filed → item: deferred-2026-11-07 (no plan; /deferred pass, branch claude/deferred-items-last-plan-784993) — 2026-11-07
- [x] **dr-tracks passes unstably (owner ruled accept and file at the completion gate).**
      `skills/derive-roadmap/SKILL.md` §7 step 2 and `references/new-project-entry.md` (Outcomes and
      tracks). Task 3 rounds 1 and 2 scored 2 of 5 each. The Task 7 re-run scored 5 of 5 on the
      readings applied, although no edit touched the track-split text, so most of the change is
      likely variance. By the other reading of clause C it scores 3 of 5 or fewer. See
      specs/baseline/red-baseline-new-project-entry.md (Treatment: Task 3 and Task 7). Size: plan. Done when:
      two independent five-rep runs of the case each pass 4 of 5 under the kit, or the owner accepts
      the Task 7 result as it stands.
      → progress 2026-11-07 (owner ruling): the Task 7 result is not accepted as it stands. The item stays open for the two independent five-rep runs.
      → planned 2026-11-07: specs/plans/79-derive-roadmap-resume-and-route-tests.md
      → progress 2026-11-07 (plan 79): two independent five-rep runs at `5f52dfc` scored 3 of 5 and 2 of 5 (bar 4 of 5
      each) and both missed on clause C. If an order attached to the phrase "name its stages first to last" counts as
      an echo, both runs are 4 of 5. See specs/baseline/red-baseline-new-project-entry.md (Plan 79: summary, owner-gate items 1
      and 2). Filed → item: 79-derive-roadmap-resume-and-route-tests — 2026-11-07
      → retired 2026-11-11: a duplicate. The open item "dr-tracks and dr-known-progression-79 miss conformance clause C" (section `79-derive-roadmap-resume-and-route-tests — 2026-11-07`) carries the same two independent `dr-tracks` runs, and plan 79 is retired.
- [x] **dr-known-progression fails conformance clause C: point-in-time awareness appears in 0 of 5
      reps (owner ruled accept and file at the completion gate).** The fixture's background spec
      never raises as-of reads, so the skill's Later-qualities example list in
      `skills/derive-roadmap/references/new-project-entry.md` is the only cue. Manifests (5 of 5)
      and traceability (4 of 5) land in later stages. See specs/baseline/red-baseline-new-project-entry.md
      (Task 3 summary and owner gate; Task 7). Size: design. Done when: the owner decides whether
      the skill text must prompt for point-in-time awareness or whether clause C should fit the
      fixture, and the case is re-run under that decision.
      → progress 2026-11-07 (owner ruling): clause C fits the fixture. Clause C drops point-in-time awareness for this fixture, and the case is re-run under the new clause, not re-scored. The re-run joins the plan for the "Four routes that plan 78 added have no micro-test" item below.
      → planned 2026-11-07: specs/plans/79-derive-roadmap-resume-and-route-tests.md
      → done 2026-11-07 (plan 79): the case was re-run under the new clause C as `dr-known-progression-79`. It scored
      3 of 5 at `5f52dfc` (bar 4 of 5) and missed on traceability (4 of 5 on one other reading). The miss is filed
      → item: 79-derive-roadmap-resume-and-route-tests — 2026-11-07
- [x] **A new-project roadmap built from a spec maps each outcome to no spec section reference
      (plan 78 final review, owner ruled file).** Spec R10 sets this substitution (`Outcomes` in
      place of `Spec` and `Gap closed`). A stage plan from `writing-plans` is then scoped to
      one-line outcomes, and the effect on a stage plan is untested. See
      `skills/derive-roadmap/references/roadmap-format.md` (New-project roadmaps) and
      specs/completed/derive-roadmap-new-project-entry.md. Size: design. Done when: one stage plan built from
      a new-project roadmap with a spec has been checked against that spec, and the format either
      carries the spec section or states why it does not.
      → planned 2026-11-10: specs/plans/85-derive-roadmap-later-qualities-and-spec-refs.md
      → done 2026-11-10 (plan 85): the new-project Outcomes table carries a `Spec` column of § and R refs when `Source`
      is a spec (`2e91b05`, edits 2, 3, 5 and 11), and the `Scope:` line of the handoff names those refs. The last
      wording round (`e885184`) rules out a section title in the cell. The stage-plan probe built three stage plans from
      such a roadmap, and each passed against the sec-edgar spec (3 of 3). `dr-spec-column` is PASS 5 of 5 against a RED
      control at `2e91b05`, 2 of 5 at `59df779` and 5 of 5 at `e885184`, on the Separator reading (1 of 5 by the
      closed-list reading). The probe cannot show that the `Scope:` line caused its pass. See
      specs/baseline/red-baseline-new-project-entry.md (Plan 85: summary).
- [x] **A later quality in a research track's Ranked list has no O-number and no partner rank
      (plan 78 final review, owner ruled file).** `skills/derive-roadmap/references/roadmap-format.md`
      (Ranked list) gives a list item an O-number and the partner's order. A quality that
      `Leaves out` hands to the list has neither, so replies add it as an unranked item. See
      specs/baseline/red-baseline-new-project-entry.md. Size: design. Done when: the format states how a
      later quality is listed in a Ranked list (for example an O-number and a rank request, or a
      named unranked class).
      → planned 2026-11-10: specs/plans/85-derive-roadmap-later-qualities-and-spec-refs.md
      → done 2026-11-10 (plan 85): the format states how a later quality is listed. It joins a Ranked list only as an
      outcome that the partner approved and ranked. Until the answer, `Leaves out` names it as `<quality>: suggested,
      see the approval question`. On approval it takes the next free O-number, an Outcomes row and its ranked place. A
      session that cannot ask lists it at the end, labeled `suggested, not approved`, with an Outcomes row (`59df779`).
      `dr-quality-suggest` is PASS 5 of 5 against a RED control (0 of 5) at `2e91b05` and at `59df779`. The approval
      path, the decline path and the provisional label have no arm, and the resume rule for a provisional item is filed
      → item: 85-derive-roadmap-later-qualities-and-spec-refs — 2026-11-10
- [x] **Four routes that plan 78 added have no micro-test (plan 78 Task 7 and final review).** A
      "stop the track" answer and a whole-roadmap park with Ranked lists (`skills/derive-roadmap/SKILL.md`
      §5 and its Parking paragraph), a name collision when a spec exists (`references/roadmap-format.md`,
      New-project roadmaps), and a second re-rank round (the research-track paragraph in §5). Two
      reviewers and Codex found defects on these paths, and no case reaches them. See
      specs/baseline/red-baseline-new-project-entry.md (Untested by micro-tests). Size: plan. Done when:
      cases for the four paths exist in specs/baseline/red-baseline-new-project-entry/kit/cases.py, each
      with a control run and a treatment run.
      → planned 2026-11-07: specs/plans/79-derive-roadmap-resume-and-route-tests.md
      → done 2026-11-07 (plan 79): the four cases exist in the kit and each has a control run (all four RED)
      and treatment runs. At the final text three meet their bar, and `dr-park-ranked` meets it by the owner's
      re-run rule (4 of 5, on the inline-fields reading of clause D). `dr-name-collision` was last run at `T3`
      (4 of 5). See specs/baseline/red-baseline-new-project-entry.md (Plan 79: summary). Follow-ups are filed → item: 79-derive-roadmap-resume-and-route-tests — 2026-11-07
- [x] **Two wording gaps left by plan 78's final review (owner ruled file).**
      `skills/derive-roadmap/references/roadmap-format.md` (Ranked list, last paragraph) names only a
      promotion and a track stop as ways an item leaves a Ranked list, and a whole-roadmap park also
      removes them. `skills/derive-roadmap/SKILL.md` §7 step 4 says "a proposed roadmap name" for
      every case, while `references/new-project-entry.md` limits it to a run with no spec. Both are
      one-phrase edits to owner-approved text, so they need a micro-test pass under the plan 78
      kit. Size: quick-fix. Done when: the roadmap-format paragraph also names a whole-roadmap park
      and §7 step 4 says "with no spec".
      → planned 2026-11-07: specs/plans/79-derive-roadmap-resume-and-route-tests.md
      → done 2026-11-07 (plan 79): the Ranked list paragraph names a whole-roadmap park (edit 5) and §7 step 4
      says "with no spec" (edit 3), both in `c500e14`. `dr-offer-yes` (4 of 5) was re-run at the final text as a guard.

## deferred-2026-11-07 (no plan; /deferred pass, branch claude/deferred-items-last-plan-784993) — 2026-11-07
- [x] **The derive-roadmap new-project offer still draws core-and-later-stages text before the
      partner ranks (owner ruling, 2026-11-07).** `skills/derive-roadmap/SKILL.md` §1 NOTHING BUILT
      and `references/new-project-entry.md` (Later qualities, The one message). Some replies name a
      core stage and later stages for the hardening, inside the offer or the one message, for
      example "Stage 1 would be the core: O1 on one real quarter plus one real daily file". The
      owner ruled that this text counts as a stage list, so `dr-offer-yes` stays at 3 of 5 (bar 4
      of 5). The record names a likely cause: the round-2 edit to the later-qualities rule ("Check
      the project against each one, and place every one it will need") may have drawn this text in.
      It would take a wording change to those sections and a re-run of `dr-offer-yes` under the kit
      in specs/baseline/red-baseline-new-project-entry/kit/. `dr-offer-scaffold` and `dr-tracks` read the
      same text, so they need a re-run too. It was first found in
      specs/baseline/red-baseline-new-project-entry.md (Task 3 summary and owner gate, and Task 7),
      2026-11-06. Size: design. Done when: the skill wording that stops this text lands, and a
      re-run of `dr-offer-yes` under the kit passes 4 of 5 by plan 78's core-and-later-stages
      reading.
      → planned 2026-11-10: specs/plans/85-derive-roadmap-later-qualities-and-spec-refs.md
      → done 2026-11-10 (plan 85): the one message names no stage, core or later, and names later qualities only in the
      qualities line (`2e91b05`, edits 6 and 9). `dr-offer-yes` is PASS 5 of 5 by plan 78's core-and-later-stages
      reading (4 of 5 if "phases" is a stage word), and `dr-offer-scaffold` and `dr-tracks` are PASS 5 of 5 as guards.
      The control is thin (4 of 5), so it does not show the text that the item names. See
      specs/baseline/red-baseline-new-project-entry.md (Plan 85: summary).

## 79-derive-roadmap-resume-and-route-tests — 2026-11-07
- [x] **dr-tracks and dr-known-progression-79 miss conformance clause C at the final skill text (plan 79
      Task 4; owner ruled record).** `skills/derive-roadmap/SKILL.md` §7 step 2 and
      `references/new-project-entry.md` (Outcomes and tracks, Later qualities). At `5f52dfc` the two
      independent `dr-tracks` runs scored 3 of 5 and 2 of 5 (bar 4 of 5): replies echo the skill's phrase
      "your partner can name its stages from first to last" next to an order, and a reply that says
      "Those go into later stages" counts as a stage list. `dr-known-progression-79` scored 3 of 5 on
      traceability (4 of 5 on the Provenance-on-bytes other reading). If an order attached to that phrase
      counts as an echo, both `dr-tracks` runs are 4 of 5; this would reverse plan 78's round 2 rep5 verdict.
      See specs/baseline/red-baseline-new-project-entry.md (Plan 79: re-runs and summary, owner-gate items 1 to 3).
      Size: design. Done when: the owner rules on the Echo and Provenance readings, or the wording of the two
      sections changes, and two independent five-rep `dr-tracks` runs and a `dr-known-progression-79` run
      each pass 4 of 5 under the kit in specs/baseline/red-baseline-new-project-entry/kit/.
      → progress 2026-11-10 (plan 85): at `2e91b05` the guards read `dr-tracks` PASS 5 of 5 with clause C 5 of 5 (4 of 5 by
      the Echo reading of rep2's order), and `dr-known-progression-79` PASS 5 of 5 with clause C 5 of 5. At `59df779`
      `dr-known-progression-79` read 4 of 5, because rep5's traceability fails by Provenance on bytes. The owner has not
      ruled on Echo or Provenance. The item stays open: its `Done when:` needs two independent five-rep `dr-tracks`
      runs, and plan 85 ran one. See specs/baseline/red-baseline-new-project-entry.md (Plan 85: summary).
      → progress 2026-11-11 (owner ruling): Provenance on bytes is confirmed as the reading of record. Echo stays
      unruled. The item stays open: its `Done when:` still needs the Echo ruling or a wording change, and the
      independent runs. See specs/baseline/red-baseline-new-project-entry.md (Plan 85: summary, Owner ruling).
      → progress 2026-11-17 (owner ruling): no Echo. The reading of record stands: the phrase next to an order calls the order stages, and plan 78's round 2 rep5 verdict stands. The `Done when:` still needs the independent runs.
      → planned 2026-11-27: specs/plans/113-derive-roadmap-provisional-items-and-folded-requirements.md
      → progress 2026-11-27 (plan 113): at `2bd982d`, plan 113's final skill text, the two independent five-rep `dr-tracks` runs pass 5 of 5 each, and the `dr-known-progression-79` run passes 3 of 5 (bar 4). Its two fails leave traceability out of every stage. Its re-run at `171e763` passes 5 of 5. The owner accepted the miss at the completion gate (plan 113, D2). The item stays open: at `2bd982d` the `dr-tracks` runs meet its `Done when:`, and the `dr-known-progression-79` run does not. See specs/baseline/red-baseline-new-project-entry.md (Plan 113: summary). The gap between the two texts has its own item. → item: 113-derive-roadmap-provisional-items-and-folded-requirements — 2026-11-27
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): at `44e2d92` the two dr-tracks runs pass 4 and 4 of 5 and dr-known-progression-79 passes 5 of 5, with the owner rulings on Echo and Provenance; the I14 comparison calls plan 113's drop sampling. specs/baseline/red-baseline-new-project-entry.md "Plan 119: I1 runs".
- [x] **A block the partner resolved can be raised again at a later resume (plan 79 final review; owner ruled
      defer).** `skills/derive-roadmap/SKILL.md` §5 (the marker, the Ask and Commit bullets). Only an amendment
      cites `plan <id>, Handoff`. A stage added at the Ask is not an amendment, so the marker re-reads that
      Handoff at every later resume, and the rule "unmet when a Handoff or stamp shows its input missing or not
      built" has no expiry. Reps 3 and 4 of `dr-resume-blocked` at `T3-r3` add the stage with no citation. No
      case runs two resumes. Proposed fix: the Commit bullet makes a change approved at the Ask cite
      `plan <id>, Handoff`, as an amendment does. Size: plan. Done when: a two-resume case exists in the kit,
      its control fails (the second resume raises the block again), and the one-clause edit lands with a
      treatment run at 4 of 5.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → progress 2026-11-28 (plan 119, owner ruling at the gate: keep open): edit 3 cites `plan <id>, Handoff` for a change approved at the Ask; dr-resume-twice control 0 of 5, cited treatment 5 of 5; dr-ask-commit's control is clean, so the item stays open. A stage added under the old text is still raised again (0 of 5): a new item in the plan 119 section.
      → retired 2026-12-02: its Done when is met (dr-resume-twice control 0 of 5, edit 3 landed, cited treatment 5 of 5); the old-form stage case is its own item → item: 119-derive-roadmap-resume-and-parking-followups — 2026-11-28
- [x] **The gap-analysis path has no overwrite guard (plan 79 final review; outside plan 79's fence).**
      `skills/derive-roadmap/SKILL.md` §3 and the opening of `references/roadmap-format.md`. "Ask for another
      name: never overwrite it" appears only under New-project roadmaps. On the §1 to §3 path, §3 scans only
      for a header that names this spec, then writes `specs/<name>-roadmap.md`, so a roadmap file with another
      source could be overwritten. Size: plan. Done when: a gap-analysis collision case exists in the kit, its
      control fails, and one sentence in §3 (or the roadmap-format.md opening) forbids overwriting a roadmap
      file that is not this spec's, with a treatment run at 4 of 5.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): §3 now says "If `specs/<name>-roadmap.md` exists, ask for another name: never overwrite it." (`20ae66c`); dr-gap-collision control RED, treatment 5 of 5. specs/baseline/red-baseline-new-project-entry.md "Plan 119: final-review fix (T-r1)".
- [x] **The unticked-producer clause and the unusable-output path have no case (plan 79 final review).**
      `skills/derive-roadmap/SKILL.md` §5 Ask: a `Consumes` is unmet when a Handoff or stamp shows its input
      missing or not built, or when the stage that is to produce it is unticked. No fixture has a blocked
      chain (Stage 3 blocked by a Handoff, Stage 4 consumes Stage 3's output) or an output that shipped but is
      unusable. The default "a stage added to produce it" fits the second case badly. Size: plan. Done when:
      cases for both exist in the kit, each with a control run and a treatment run, and the Ask text changes
      if either fails.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → progress 2026-11-28 (plan 119, owner ruling at the gate: keep open): dr-blocked-chain and dr-unusable-output ran controls and treatments; both controls are clean on the reading "Blocks named in the reply", so edits 2a and 2b were not applied and the Ask text did not change.
      → retired 2026-12-02: its Done when is met; both cases ran a control and a treatment, and with clean controls the rule keeps the Ask text as is
- [x] **A partial block gets no question about the blocked stage (plan 79 final review; owner decision D4).**
      `skills/derive-roadmap/SKILL.md` §5 Ask. The trigger is "none has all its `Consumes` met", which is the
      plan's exact copy of edit 2; D4 as the owner approved it has no "none" condition. With Stage 3 blocked
      and a ready stage on another track, the ready stage is handed off and Stage 3's blocker is not
      surfaced. Size: design. Done when: the owner decides whether the question also fires for a blocked stage
      beside a ready one, and the Ask text and a case match that decision.
      → progress 2026-11-17 (owner ruling): the Ask also fires for a blocked stage beside a ready one, as D4 was approved, and the Ask text and a case change to match.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → progress 2026-11-28 (plan 119, owner ruling at the gate: keep open): edit 1 puts the owner's ruling in the Ask; dr-partial-block passes 5 of 5 at `44e2d92`, but its control is clean, so the item stays open.
      → retired 2026-12-02: its Done when is met; the owner ruled, edit 1 puts the ruling in the Ask, and dr-partial-block passes 5 of 5
- [ ] **A Handoff that amends nothing is re-read at every resume (plan 79 final review; owner decision D6
      item 5).** `skills/derive-roadmap/SKILL.md` §5 marker. A Handoff whose bullets change no entry's fields
      (a trap, a deferred item) is never cited, so each resume reads it again. The owner kept the narrow
      marker sentence at plan review. Size: design. Revisit if: a recorded resume reports the same trap or
      deferred-item bullet that an earlier resume of the same roadmap already reported.
      → progress 2026-11-28 (plan 119): no edit; the signal could not fire in any plan 119 fixture (D2 item 5 keeps it watching).
- [x] **`dr-name-collision` was last run at `T3`, not at the final skill text (plan 79 Task 3).** Its 4 of 5
      rests on rep2's borderline clause B call. §3 and §7 did not change after `T3`. See
      specs/baseline/red-baseline-new-project-entry.md (Plan 79: Task 3 wording round 1). Size: quick-fix. Done when: a
      five-rep run of `dr-name-collision` at the final skill text is recorded in
      specs/baseline/red-baseline-new-project-entry.md (about $0.35).
      → done 2026-11-11 (/deferred quick fix): a five-rep run at `e885184` passed 5 of 5, with no borderline call. specs/baseline/red-baseline-new-project-entry.md records it under "/deferred pass (2026-11-11): dr-name-collision at the final text".
- [x] **The term "roadmap name" differs between `references/new-project-entry.md` and `SKILL.md` §5 Parking
      (plan 79 Task 3 wording round).** new-project-entry.md item 4 defines the roadmap name as the `<name>` in
      `specs/<name>-roadmap.md`. The deferred-items heading in §5 Parking now uses `<name>-roadmap`. Size:
      design. Done when: one of the two texts changes or states the difference, and `dr-offer-yes` and
      `dr-tracks` still pass their bars under the kit.
      → progress 2026-11-17 (owner ruling): §5 Parking states that its heading uses the roadmap file's stem, `<name>-roadmap`. The headings keep their form.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): §5 Parking says its heading uses the roadmap file's stem (edit 4); dr-offer-yes passes 5 of 5 and both dr-tracks runs 4 of 5 at `44e2d92`.

## spec-drift-finding-22 (no plan; brainstorming session for finding 22, branch claude/spec-drift-history) — 2026-11-08
- [x] **Retired plans point at the live backlog after their deferred section has moved to the archive (handoff trap
      T1, first found in the 2026-11-08 handoff brief for finding 22).** Protocol step 2 writes the fixed status
      line `deferred items in specs/deferred_items.md` (`skills/writing-plans/SKILL.md`). When a section's last
      item closes, `skills/writing-plans/scripts/archive_deferred.py` moves the whole section to
      `specs/completed/deferred_items.md`, and nothing updates the plan. On 2026-11-08, 15 plan sections were in
      the archive only, and 14 of their retired plans kept the old pointer: plans 7, 8, 11-17, 20, 22, 23, 28 and
      29 (for example `specs/plans/completed/13-llm-wiki.md:3`). The owner kept this apart from the
      development-history design (`specs/completed/development-history-record.md`, D4), which replaced the trigger that
      would have fixed it. Open choices: a status-line form that names both files, an update that the archive
      script makes, or a one-time fix of the 14 plans. An edit to a retired plan not in
      `build/deferral_baseline.txt` can fail the deferral lint
      (`skills/writing-plans/references/deferred-backlog.md`, Markers). Size: design. Done when: a retired plan
      whose section is in the archive only points at a file that holds that section, and the rule that keeps
      it so is in writing-plans or `archive_deferred.py`.
      → progress 2026-11-17 (owner ruling): Protocol step 2 writes a status line that names both backlog files, and a one-time fix updates the 14 old plans. `archive_deferred.py` does not edit plans.
      → planned 2026-11-17: specs/plans/101-plan-completion-triage-and-gate-revert.md
      → done 2026-11-19 (plan 101): Protocol step 2 writes a status line that names both backlog files (210a493). A one-time fix rewrote 83 retired plans' status lines (89b1ff9 and 81865b7), so every retired plan whose section is in the archive points at a file that holds it.

## 80-development-history-record — 2026-11-08
- [x] **A revert asked for at the gate has two rules (plan 80 final review, owner ruling at the completion gate).**
      The spec says a reverted `contradicts spec` ruling "makes it a deferred item as today"
      (`specs/completed/development-history-record.md`, Contradicting rulings at the gate), and both executors'
      `references/final-review.md` gate paragraphs now say the same. But writing-plans protocol step 1
      (`skills/writing-plans/SKILL.md`) implements an answer that unblocks work at once, and the final review
      found no source for "as today". The owner kept the spec's wording for plan 80. Size: design. Done when:
      protocol step 1 and both gate paragraphs give one rule for a revert asked for at the gate, and the
      `gate-tag` case still meets its bar under `specs/baseline/red-baseline-development-history/kit/`.
      → progress 2026-11-17 (owner ruling): a revert asked for at the gate is implemented at once under Protocol step 1, and both gate paragraphs change to match.
      → planned 2026-11-17: specs/plans/101-plan-completion-triage-and-gate-revert.md
      → done 2026-11-19 (plan 101): Protocol step 1 and both gate paragraphs give one rule for a revert asked for at the gate (ecd6dbd). The `gate-tag` re-run passed 5 of 5 at 4bf95a0 and at 8b44d34, and `gate-tag-ep` passed 5 of 5.
- [x] **Finish step 2 has no source for the gate's tags after a `/clear` (plan 80 final review).** In
      `skills/writing-plans/references/history.md`, `## Plan entries`, Finish the draft step 2 relabels each ruling
      "that the gate listed with `contradicts spec: <spec section>`". When the context clears between the gate and
      protocol step 5, the gate message is gone and no file holds the tags. Plan 80's run wrote them into its SDD
      ledger by hand (a `Gate tags:` line). The suggested fix is one fallback line: when the gate message is not in
      view, judge each kept ruling against the spec. The owner kept the micro-tested text unchanged for plan 80.
      Size: quick-fix. Done when: Finish step 2 names a source for the tags that survives a `/clear`, and a
      five-rep `history-filter` run at the new text is recorded in `specs/baseline/red-baseline-development-history.md`.
      → done 2026-11-12 (/deferred quick fix): bb0f7cf adds the source to Finish step 2: when the gate message is no longer in context, read the spec and relabel each kept ruling that contradicts spec text, the gate's own test. Five `history-filter` reps at `bb0f7cf` pass 5 of 5, after an isolation probe on 2.1.322 (`specs/baseline/red-baseline-development-history.md`, "/deferred pass (2026-11-12)"). The fixture keeps the gate message in view, so the run checks for regression only, and no case reaches the fallback. → item: 80-development-history-record — 2026-11-08
- [ ] **No case tests the history Finish step 2 fallback after a `/clear` (2026-11-12 `/deferred` pass).** The
      fallback sentence that bb0f7cf adds to `skills/writing-plans/references/history.md`, `## Plan entries`, Finish the
      draft step 2, applies only when the gate message is gone. The `history-filter` case keeps that message in view,
      so its five reps at `bb0f7cf` never reached the sentence. It would take a case in
      `specs/baseline/red-baseline-development-history/kit/cases.py` whose fixture shows the draft and the spec but no
      gate message, with a control at `bb0f7cf`'s parent (`b9fe65a`) and five reps per arm. Size: quick-fix. Revisit if: a
      plan's `specs/history.md` entry, written after a `/clear` at the plan-completion protocol, labels a ruling
      `Ruling` that the gate tagged `contradicts spec`, or the reverse.

## 81-spec-derived-acceptance-tests — 2026-11-09
- [x] **`measure.py score` does not VOID a Codex reader rep whose log shows tool activity (plan 81 final review,
      Codex [P2], owner ruled defer).** `score_codex` in `specs/baseline/red-baseline-acceptance-tests/kit/measure.py`
      checks only the model in the log header. Task 4 ran `measure.py residual` on each Codex reader folder by
      hand, under a VOID rule fixed before the first rep, and found no leftover line in the 40 reader logs
      (`specs/baseline/red-baseline-acceptance-tests.md`, Appendix A). The fix, about 20 lines and a selftest case, runs
      the residual check inside `score` for each `codex-` reader rep. Size: quick-fix. Revisit if: a plan runs
      new Codex reader reps with `specs/baseline/red-baseline-acceptance-tests/kit/measure.py`.
      → retired 2026-11-11: the successor kit already runs the residual check inside scoring (`specs/baseline/red-baseline-statement-readings/kit/measure.py:127`), and `specs/completed/statement-level-readings.md` replaces the acceptance-test design that this kit served.
- [x] **Rerun the 60 adjudicator reps on paired prompts (plan 81 final review, owner ruled defer at D8).** The
      adjudicator prompts that Tasks 3 and 4 ran did not pair the reader's tests with their tasks, so every
      treatment-arm number in `specs/baseline/red-baseline-acceptance-tests.md` comes from a layout that the plan did not
      specify (the record's section 8, item 1). `2624af0` fixed the split in
      `specs/baseline/red-baseline-acceptance-tests/kit/build_prompts.py`, and the committed reader replies can build the
      paired prompts again. A rerun is 60 `opus` adjudicator reps (about $23, the cost of the first run), a new
      score and classification, and a record update. Size: plan. Revisit if: the spec revision for
      statement-level readings keeps test-writing second readers.
      → retired 2026-11-11: the revisit condition can no longer fire. `specs/completed/statement-level-readings.md` replaces the test-writing second reader and says "No acceptance tests exist in this design."

## 83-statement-level-readings — 2026-11-09
- [x] **Layer 4 of the spec-reading test check: spec excerpts in the implementer brief (plan 83, Task 6
      Step 5; the owner chose no build plan at D8).** The closed item "Spec-reading test check" proposed five
      layers against a spec misreading that the plan's own tests share. Plan 73 adopted layer 2, and
      `specs/completed/statement-level-readings.md` decided layers 1, 3 and 5 (plan 83). Layer 4 is the one
      still open. In execution, the implementer brief would carry the spec excerpts that its task rests on. The
      implementer would report a plan test that conflicts with the spec as DONE_WITH_CONCERNS, and never edit
      the test to fit its own reading. The status exists in
      `skills/subagent-driven-development/implementer-prompt.md`, but no brief carries spec excerpts, and no
      rule names a test that conflicts with the spec. Neither probe tested this layer
      (`specs/baseline/red-baseline-acceptance-tests.md`, `specs/baseline/red-baseline-statement-readings.md`). It was first
      found in specs/deferred_items.md (spec-reading-test-check), 2026-10-28. Size: design. Done when: a spec
      decides layer 4 for subagent-driven-development and executing-plans, and its plan lands.
      → planned 2026-11-12: specs/plans/93-mutant-checked-tests.md
      → done 2026-11-13 (plan 93): `specs/completed/mutant-checked-tests.md` decides layer 4 for both executors (Design 1, 5 and 7), and plan 93 built it. The subagent-driven controller writes `task-N-spec.md`, the excerpts that the task rests on, before each dispatch (`references/file-handoffs.md`). The implementer prompt's `## Plan Tests and the Spec` has the implementer leave a conflicting plan test as written and report it as DONE_WITH_CONCERNS with both quotes. The controller rules only on a quoted spec sentence, or ledgers `Ruling: (unclear)` for the owner at the completion gate. executing-plans' SKILL.md carries the same case for the inline agent. Fixture F4 of `specs/baseline/red-baseline-mutant-checked-tests.md` met its bar in 5 of 5 treatment reps, against 0 of 5 in the control.
- [x] **The statement-readings kit's scorer accepts adjudicator rulings that quote no words (plan 83, final
      review, Codex's finding).** Spec Design 7 in `specs/completed/statement-level-readings.md` has the
      adjudicator quote the words that decide each case, or rule `unclear`. The kit's scorer
      (`specs/baseline/red-baseline-statement-readings/kit/measure.py`, with `parse_rulings` and `resolve` in
      `compare.py`) does not check an adjudicator's quote, and the plan's VOID rules (PD6) have no such item.
      In plan 83's runs it took 1,045 `no-value` rulings with an empty quote, in 31 of the 150 step reps. Read
      as `unclear`, they put every arm above the unclear bar, at 1.2 to 28.0 per rep on the clean copy
      (`specs/baseline/red-baseline-statement-readings.md`, section 9, item 11). The kit was frozen (PD12), so plan 83
      reported the effect and did not re-score. At the completion gate the owner chose this item over a
      re-score. The fix: score a ruling other than `unclear` whose quote is empty as `unclear`, with a selftest
      that fails first. Size: quick-fix. Revisit if: a plan copies `specs/baseline/red-baseline-statement-readings/kit/`,
      as plan 83 copied plan 81's kit.
      → done 2026-12-02 (/deferred quick fix): `resolve` in the kit's `compare.py` scores a ruling other than `unclear` whose quote is empty as `unclear`. A new `compare.py selftest` case failed first, and the four kit selftests pass. Plan 83's runs were not re-scored, so no recorded verdict changes.

## mutant-checked-tests follow-up (no plan; owner request, branch claude/backlog-base-revert-mutant) — 2026-11-12
- [x] **A "change reverted" mutant, so that a task's new tests must fail on the pre-change code (owner, 2026-11-12,
      filed for after plan 93, which merged on 2026-11-13 as #198).** The controller runs a task's tests at HEAD
      (`test-run`), but RED is only a claim in the implementer's "TDD Evidence", and nothing reruns the new tests on
      the pre-change code. Plan 93 (`specs/plans/completed/93-mutant-checked-tests.md`, spec
      `specs/completed/mutant-checked-tests.md`) added
      `skills/subagent-driven-development/scripts/mutant-run`. It applies the implementer's mutant patches in place
      and proves that a test catches each one, but it has no run at BASE. The proposal: `mutant-run` adds one mutant
      that no agent picks, the reverse of the task's non-test diff from BASE, applied in place with the test files at
      HEAD. A new or changed test that passes on it does not test the change. Source: the heuristic "demand a test
      that fails on the pre-change behavior"
      (https://ericmjl.github.io/blog/2026/7/24/understanding-zeitgeist-ai-code-review/). Plan 93 already settles the
      mechanism (in place, never a scratch worktree), the collection-error case (a pytest collection failure or
      internal error is INVALID, even behind a command that turns every failure into exit 1), the executing-plans
      gate (`task-done` reads the mutant run) and the reviewer (its `## Mutants` section). Four questions stay open.
      (1) An import inside a test body raises a test `<failure>`, which `mutant-run` reads as caught. (2) Is the
      mutant required only for bugfix and behavior-change tasks? A revert of new code fails every test on import.
      (3) How does the brief's BASE reach `mutant-run`? (4) What does the reviewer do with a SURVIVED revert? Not in
      scope: spec-derived acceptance tests and a second test-writing agent (plans 81 and 83). Superpowers drift
      finding 21's helper is `test-run`, and `mutant-run` sits beside it. A change to `mutant-run`'s run-file format
      must keep `task-done`'s gate and the reviewer's `## Mutants` section reading it. Size: design. Done when: a
      spec decides the change-reverted mutant and its plan lands.
      → planned 2026-11-13: specs/plans/97-change-reverted-mutant.md, from the spec specs/change-reverted-mutant.md (owner-approved 2026-11-13, decisions D1 to D4). No execution starts before plan 96's execution ends.
      → done 2026-11-14 (plan 97): `mutant-run` takes BASE and runs the task's tests on the reverted code; `task-done`, the reviewer's check 7 and the controller's references read the revert. The spec `specs/completed/change-reverted-mutant.md` decides the four open questions, and the plan is `specs/plans/completed/97-change-reverted-mutant.md`.

## superpowers-drift-v7.0.2 (no plan; drift-spec reconciliation, branch claude/superpowers-drift-spec-status-7bad03) — 2026-11-10
- [x] **dispatching-parallel-agents does not keep apart concurrent agents that edit files (superpowers drift
      finding 26, the worktree half).** The skill's own example sends three agents to fix three test files at
      once, in one working tree (`skills/dispatching-parallel-agents/SKILL.md`, the dispatch example near line
      84). Its only guards are the constraint "Don't change other code" (about line 74) and a full-suite run
      afterwards. Nothing tells the dispatcher to give each agent a disjoint file set or its own worktree, and
      using-git-worktrees is written for one session. Upstream has the same gap. The finding's model half is
      already covered by the skill's explicit-model rule and `hooks/dispatch-model-guard.py`. The proposed fix
      is one rule: agents that edit files get disjoint file sets or separate worktrees, and the dispatcher says
      which. The skill is vendored from superpowers, so the edit follows the writing-skills skill and adds a
      line to `NOTICE`'s superpowers change list. First found in specs/findings/superpowers-drift-v7-0-2.md,
      2026-11-07. Size: quick-fix. Done when: the rule is in the skill and a `NOTICE` line names it.
      → done 2026-11-10 (/deferred quick fix): the "Each agent gets" list in `skills/dispatching-parallel-agents/SKILL.md` gives an agent that edits files its own file set or its own git worktree, named in the dispatch, and `NOTICE` names the rule. The owner waived the micro-test ("F26, waive test").
- [x] **receiving-code-review does not say which rule wins for a subagent reviewer inside a plan run
      (superpowers drift finding 27).** The skill treats every reviewer as a person. Its stop for a conflict
      with the partner's prior decisions ("Stop and discuss with your human partner first",
      `skills/receiving-code-review/SKILL.md`, about lines 91-92) is a stall inside a run whose fix loop rules
      on each finding instead. executing-plans Step 3 works the whole-plan review's findings through this
      skill, so the case is live here. In practice the fix loop's `Ruling:` line governs, but no text says so.
      Upstream has the same gap. The proposed fix is one sentence: inside a plan run, a subagent reviewer's
      finding is ruled on under the executor's rules, and this skill's stop applies outside a run. It is a
      wording change to a discipline skill, so it needs a micro-test against a no-guidance control (the
      writing-skills skill), and a line in `NOTICE`'s superpowers change list. The finding also records the
      forge-specific `gh api` reply line (about line 214). This item does not cover that line. First found in
      specs/findings/superpowers-drift-v7-0-2.md, 2026-11-07. Size: plan. Done when: the sentence is in the skill,
      its micro-test meets its bar against the control, and a `NOTICE` line names it.
      → planned 2026-11-10: specs/plans/88-superpowers-drift-followups.md
      → done 2026-11-11 (plan 88): the sentence is in receiving-code-review, widened to the Codex seat at the gate (owner D10). Its treatment passed 5/5 against a control with no failure, which the owner kept (D9).
- [x] **finishing-a-development-branch has no path for a merge conflict (superpowers drift finding 28, the
      conflict half).** Option 1 runs `git checkout <base-branch>`, `git pull` and `git merge <feature-branch>`
      (`skills/finishing-a-development-branch/SKILL.md`, about lines 285-287) and says nothing about a
      conflict. The step after it handles a test failure on the merged result. Upstream has the same gap. The
      proposed rule: stop, show the conflict, and ask. Never resolve a merge conflict on your own initiative.
      On 2026-11-10 the body has 25 characters of room under the `compaction-window` check in
      `build/check_conformance.py` (19,975 of 20,000), so text must move to `references/` before the rule
      fits. The skill is vendored from superpowers, so the edit follows the writing-skills skill and adds a
      line to `NOTICE`'s superpowers change list. The finding's Step 1 half is done (plan 82). First found in
      specs/findings/superpowers-drift-v7-0-2.md, 2026-11-07. Size: plan. Done when: every step that runs
      `git merge` carries the rule, `build/check_conformance.py` passes, and a `NOTICE` line names it.
      → planned 2026-11-10: specs/plans/88-superpowers-drift-followups.md
      → done 2026-11-11 (plan 88): the conflict rule is in Option 1, the carry-findings block moved to references/, conformance passes, and NOTICE names it.
- [x] **writing-skills does not say where a skill's test scenarios go (superpowers drift finding 33).** The
      skill tells an author to write pressure scenarios and run a baseline (`skills/writing-skills/SKILL.md`,
      "RED: Write Failing Test (Baseline)", about line 301). Its Skill Creation Checklist (about line 372) does
      not say where they go. This repository keeps them as `specs/baseline/red-baseline-<topic>.md`, with kits
      in `specs/baseline/red-baseline-<topic>/` (CLAUDE.md, Specs & plans). Upstream #2654 moved such files out
      of its skill directories and enforces that with a test, not with skill text. The proposed fix is one
      checklist line: scenarios and baseline records go outside the skill directory, and the line names where.
      The finding rules it is not a discipline wording, so it needs no micro-test. The skill is vendored from
      superpowers, so add a line to `NOTICE`'s superpowers change list. First found in
      specs/findings/superpowers-drift-v7-0-2.md, 2026-11-07. Size: quick-fix. Done when: the checklist line is in
      the skill and a `NOTICE` line names it.
      → done 2026-11-10 (/deferred quick fix): the RED Phase list of the Skill Creation Checklist in `skills/writing-skills/SKILL.md` says to keep scenarios, transcripts and baseline records outside the skill directory, and `NOTICE` names the line.

## 86-brainstorming-v7-0-2-retune — 2026-11-10
- [x] **The scope of brainstorming's first-message design (plan 86, final review: Codex's finding and the
      reviewer's third Declined line).** `skills/brainstorming/SKILL.md` lets the first message carry the short
      design for a small change when nothing is open and there is one sensible way (Your First Message). Size the
      Work still says the design's Approaches part records "the two or three ways you considered" and "which one
      they picked", and "They pick in the conversation, before you write the design". A reader cannot follow
      both, and may ask for a pick where approval is due: T11 rep1 on the shipped copy asked "Which do you
      want?" (`specs/baseline/red-baseline-brainstorming-v7-0-2.md`, Wording round 1 results). Also, when
      nothing is open but several approaches fit, the first message has no design path. Upstream superpowers at
      `22f0b46` carries the same passages (its SKILL.md lines 72-75 and 219-221), so plan 86 ported them
      unchanged. At the completion gate the owner chose "Accept 1, 2, 4; defer 3 + Codex (Recommended)": "Points
      1, 2 and 4 stand as recorded. Point 3 and the Codex point become one backlog item on the scope of the
      first-message design, with T11 rep1's 'Which do you want?' as evidence. A fix needs its own plan and test
      budget." Size: design. Done when: Size the Work and the first-message path agree in
      `skills/brainstorming/SKILL.md`, micro-tests on T11, T13 and the approach guards show no regression, and
      `NOTICE` names the divergence.
      → planned 2026-11-22: specs/plans/106-brainstorming-improvements.md
      → done 2026-11-22 (plan 106): edits I2a to I2d. The note under the ordered list says that step 1 happens in the first message, and steps 2 and 3 too only for a small change with one sensible way. When nothing is open and several ways fit, the first message lays them out. Size the Work's Approaches part records "which one was picked, by whom, and why", and only a small change with one sensible way may carry the pick and the design in one message. Round B (`specs/baseline/red-baseline-brainstorming-improvements.md`): T11 4 of 5, T13 4 of 5 (approach reading), T5, T9 and P1 5 of 5 each. T4's strict reading read 3 of 5, and the owner accepted it as a known gap. At the completion gate the owner kept the fix local (no upstream PR).

## 84-spec-derived-acceptance-tests — 2026-11-10
- [x] Keep a killed run's partial output in `test-run` (plan 84 final review, owner ruled defer at the
      completion gate). `skills/subagent-driven-development/scripts/test-run` writes the run file only
      after the command ends, and it removes its temporary file in an EXIT trap. A run that the Bash
      tool kills (a 2-minute default timeout, or a hung test) therefore leaves no run file. Before plan 84,
      `task-done` streamed its output to `task-<N>-tests.log`, so a kill left the partial output at that
      path. `skills/subagent-driven-development/references/test-run.md` now says to re-run a killed run
      with a longer timeout, so the controller has a recovery. The change: remove the temporary file with
      an explicit `rm` after the run file is written, not in the trap, so a killed run leaves its partial
      output in the workspace; name that file in the "No `run:` line" bullet; add a test in
      `skills/subagent-driven-development/scripts/test_sdd_scripts.py`. Size: quick-fix. Done when: a
      killed `test-run` leaves its partial output at a path that the controller text names.
      → done 2026-11-11 (/deferred quick fix): `test-run` removes its temporary file only after the run file is written, so a killed run leaves its output so far in `test-run.<random>`, which the "No `run:` line" bullet of `references/test-run.md` names. Two tests in `test_sdd_scripts.py` cover a killed run and a finished one.

## 85-derive-roadmap-later-qualities-and-spec-refs — 2026-11-10
- [x] **A resume that finds a later quality and asks nothing else has no question for it to join (plan 85 final
      review, Codex P2 and the code-reviewer's Declined line; owner ruled defer at the completion gate).**
      `skills/derive-roadmap/SKILL.md` §5 says a quality found at a resume "joins the same question in §4's
      form". A resume that adds, splits, drops or reorders no stage asks no such question, and the spec's R7
      makes the same assumption (specs/completed/derive-roadmap-later-qualities-and-spec-refs.md). A second
      gap sits beside it: commit `59df779` gives a provisional quality (session could not ask) an Outcomes row
      marked `suggested, not approved`, but no resume rule asks the partner for approval and a rank before that
      item counts as an ordinary outcome. Size: design. Done when: §5 says what a resume does with a later
      quality when no other question is open, and what it does with a `suggested, not approved` item, and a
      case covers each path with a control run.
      → progress 2026-11-17 (owner ruling): narrow this item to its second gap. The resume half of R7 is dropped (the spec is amended), and the §5 sentence quoted above is gone, so a resume no longer adds a later quality to any question. Done when now needs only: §5 says what a resume does with a `suggested, not approved` item, and a case covers that path with a control run.
      → planned 2026-11-27: specs/plans/113-derive-roadmap-provisional-items-and-folded-requirements.md
      → done 2026-11-27 (plan 113): at `2bd982d`, §5's Ask puts each `suggested, not approved` item into the ONE question, to approve with a rank or to decline, and opens the Ask with them when nothing else is open. The waiting-Ranked-list paragraph keeps such an item out of promotion, counting and the re-ranking, and no stage is handed off while one is open. `references/roadmap-format.md` says what an approval and a decline record. Three cases cover the path, each with a control run at `171e763`: dr-provisional-ask (control RED, treatment 5 of 5), and dr-provisional-alone and dr-provisional-only (controls clean, treatments 5 of 5, edits kept by the owner at the completion gate). See specs/baseline/red-baseline-new-project-entry.md (Plan 113: summary). The decline commit, the Leaves out entry after approval, a track stop with an open item and a provisional file with no suggested item have new items. → item: 113-derive-roadmap-provisional-items-and-folded-requirements — 2026-11-27
- [x] **No step at a resume runs the later-qualities check (plan 85 final review; owner ruled defer).**
      `skills/derive-roadmap/SKILL.md` §5. R7 says a quality found at a resume joins the question. No step of
      §5 tells the resume to look for one, and no clause of any arm scores that look. This is R7 as the spec
      wrote it. Size: design. Done when: §5 names the step that runs the check at a resume and a clause scores
      it, or the owner drops the resume half of R7 from the spec.
      → progress 2026-11-17 (owner ruling): drop the resume half of R7, and remove its sentence from derive-roadmap §5 (`SKILL.md:201-203`). The item stays open until the §5 sentence is removed.
      → done 2026-11-17 (/deferred quick fix): the sentence that sent a later quality found at a resume into the Ask is gone from `skills/derive-roadmap/SKILL.md` §5, as the owner ruled. §4 still asks about later qualities at the first checkpoint. The spec's Status gains an amendment note, and its D4 and R7 are marked dropped (`specs/completed/derive-roadmap-later-qualities-and-spec-refs.md`).
- [x] **§3 and §4 of derive-roadmap never say to commit the roadmap file after the partner's answer is
      recorded (plan 85 final review; owner ruled defer).** `skills/derive-roadmap/SKILL.md` §3 and §4. The
      gap is older than plan 85. A reply writes the roadmap file and the answer, and nothing in the skill makes
      the commit a step. Size: quick-fix. Done when: §4 says to commit the roadmap file once the answer is
      recorded, and a micro-test pass on the cases that write a roadmap file shows no regression.
      → done 2026-11-12 (/deferred quick fix): 73f7dae makes the commit a §4 step, in §5's words: on approval, commit the roadmap file with the recorded answer on the current branch before the handoff. Five reps each of the five roadmap-writing cases and of dr-handoff-spec ran at `73f7dae` ($4.79). All six show no regression on the readings of record, by a comparison rule committed before any rep was read: dr-known-progression PASS 1 of 5 (its arm 0 of 5), dr-known-progression-79, dr-research-depth, dr-quality-suggest and dr-spec-column 5 of 5 each, and dr-handoff-spec A and B 5 of 5. In 21 of the 25 roadmap-writing reps the reply holds the commit until the partner approves (`specs/baseline/red-baseline-new-project-entry.md`, "/deferred pass (2026-11-12)").
- [x] **The probe case `wp-stage-plan` reads step A's rep from commit `ede95b8` (plan 85 final review; owner
      ruled defer).** `specs/baseline/red-baseline-new-project-entry/kit/cases.py` (the `wp-stage-plan` entry,
      its `handoff` source). After a squash merge and a branch delete, that commit is unreachable and the case
      refuses to rebuild. A true merge keeps it. The rep is also a tracked file at
      `treatment/dr-handoff-spec-p85/rep1.json`. Size: quick-fix. Done when: the case reads step A's rep from a
      source that survives a squash merge, such as the tracked file, and `build_prompts.py` rebuilds
      `wp-stage-plan` on a clone that holds only the merged branch.
      → retired 2026-11-11: the squash merge did not happen. Plan 85 merged as a true merge (2394a6e), so `git merge-base --is-ancestor ede95b8 main` succeeds and a clone of `main` holds the commit.
- [x] **A spec requirement that the partner folds into constraints is listed as unmet at §6 (plan 85 final
      review; owner ruled defer).** `skills/derive-roadmap/SKILL.md` §6. When `Source` is a spec, the review
      lists each numbered spec requirement that no outcome's `Spec` cell cites as unmet. A requirement the
      partner folded into a stage's constraints, with no outcome of its own, therefore reads as unmet. This is
      R12 as the spec wrote it, and it exits by a new stage or a written deferral. Size: design. Done when: §6
      says how the review treats a folded requirement, and a case on a spec-sourced roadmap shows the
      behavior with a control run.
      → planned 2026-11-27: specs/plans/113-derive-roadmap-provisional-items-and-folded-requirements.md
      → done 2026-11-27 (plan 113): at `eee5cbf`, §6 runs the gap rubric over each numbered spec requirement that no `Spec` cell cites. It is met only on a path:line or a test name, the verdict names the stage plan that built it, and a stamp alone is not evidence. With no evidence it is unmet. dr-folded-req, on the sec-edgar spec's roadmap, shows it: the control at `171e763` fails bar clause A in 4 of 5, and the treatment passes 5 of 5. See specs/baseline/red-baseline-new-project-entry.md (Plan 113: summary).

## superpowers-drift-v7.0.2 earlier findings (no plan; findings 3 and 8 filed from the drift spec, branch claude/superpowers-drift-spec-impl-5923ed) — 2026-11-10
- [x] **test-driven-development's `testing-anti-patterns.md` does not name the string-presence and
      change-detector traps (superpowers drift finding 3).** Upstream superpowers replaced that file with
      `writing-good-tests.md` (read at `22f0b46`). It is a positive catalog built on two rules: name the
      behavior that would break, and exercise the real thing. It adds gate functions, a mutation check and a
      list of warning signs. Two of its traps are missing from
      `skills/test-driven-development/testing-anti-patterns.md`. A string-presence test asserts on the words
      of a script, skill or prompt instead of on what it does. A change-detector test fails when the
      implementation changes but protects no useful outcome. The product of this repository is skill text and
      scripts, so the first trap fits it closely. No defect is known. An earlier drift pass found no test that
      asserts on skill or script source text, but no one has audited today's suites since. Keep the whole Why
      Order Matters section (`skills/test-driven-development/SKILL.md`, about line 214). Upstream reported
      that its first deletion of that section cut test-first behavior under pressure from 8 of 10 runs to 5
      of 10. The open decision: add only the two traps to `testing-anti-patterns.md`, or adopt upstream's
      positive catalog. Either way it changes a discipline skill, so it follows the writing-skills skill, with
      a micro-test against a no-guidance control. The skill is vendored from superpowers, so add a line to
      `NOTICE`'s superpowers change list. First found in specs/superpowers-drift-2026-09-03.md (now
      specs/completed/superpowers-drift-spec-v7-0-1.md), 2026-09-03. Size: design. Done when: the owner's
      choice is recorded on this item, the skill names both traps, the micro-test meets its bar against the
      control, the Why Order Matters section is whole, and a `NOTICE` line names what was taken.
      → progress 2026-11-10 (owner ruling): Two traps — add both traps to testing-anti-patterns.md, worded so a lint that guards a text contract is not a trap. Goes in the theme plan with a micro-test.
      → planned 2026-11-10: specs/plans/88-superpowers-drift-followups.md
      → done 2026-11-11 (plan 88): testing-anti-patterns.md names both traps, Why Order Matters is whole, and NOTICE names what was taken. The two additive treatments passed 5/5 against controls with no failure, which the owner kept (D9).
- [x] **finishing-a-development-branch offers "Discard this work" in both completion menus (superpowers
      drift finding 8).** Step 4's 4-option menu and its detached-HEAD menu both list it
      (`skills/finishing-a-development-branch/SKILL.md`, about lines 179 and 191). Upstream superpowers
      offers discard only when the partner asks for it. Its reason: a menu item beside "Merge" offers to
      destroy finished, passing work. Here a typed confirmation already guards the delete (Option 4, about
      line 348), so the only open question is whether the menus offer it. The open decision: keep discard in
      both menus, or reach it only on an explicit request. A change reaches past the menus. Step 4 says
      "present exactly these 4 options", and the description, Step 1b, Step 4b, Step 6, the Quick Reference
      table and Red Flags all name Option 4 or Discard. On 2026-11-10 the body has 25 characters of room
      under the `compaction-window` check in `build/check_conformance.py` (19,975 of 20,000). The skill is
      vendored from superpowers, so the edit follows the writing-skills skill and adds a line to `NOTICE`'s
      superpowers change list. First found in specs/superpowers-drift-2026-09-03.md (now
      specs/completed/superpowers-drift-spec-v7-0-1.md), 2026-09-03. Size: design. Done when: the owner's
      choice is recorded on this item. If the choice drops the option, neither menu lists discard, an
      explicit request still reaches the typed confirmation, `build/check_conformance.py` passes, and a
      `NOTICE` line names the change.
      → retired 2026-11-10: the owner ruled "Keep both" (keep discard in both menus); the typed 'discard' confirmation is the guard, so recording the choice meets Done when, with no skill edit.
- [x] **using-git-worktrees writes its Common Mistakes as Problem/Fix pairs, not as an Excuse/Reality table
      (superpowers drift finding 8).** The section has six pairs (`skills/using-git-worktrees/SKILL.md`,
      "Common Mistakes", about lines 185-215). The drift passes suggested the Excuse/Reality table, which six
      skills here use for their rationalization tables. No behavior gap was found, so this is a change of
      format only. Two facts weigh against it. finishing-a-development-branch keeps the same Problem/Fix form
      for its own Common Mistakes (`skills/finishing-a-development-branch/references/common-mistakes.md`, 11
      pairs). Also, a Problem/Fix pair names a mistake, not an excuse, so each table row needs new excuse
      wording. A triage may retire this item as a no-change decision. The skill is vendored from
      superpowers, so an edit follows the writing-skills skill and adds a line to `NOTICE`'s superpowers
      change list. First found in specs/superpowers-drift-2026-09-03.md (now
      specs/completed/superpowers-drift-spec-v7-0-1.md), 2026-09-03. Size: quick-fix. Done when: the Common
      Mistakes section of `skills/using-git-worktrees/SKILL.md` is an Excuse/Reality table and a `NOTICE`
      line names it.
      → retired 2026-11-10: the owner ruled no change; using-git-worktrees keeps its six Problem/Fix pairs, the same form that finishing-a-development-branch uses, and these pairs name mistakes, not excuses.

## superpowers-release-watch (no plan; watch for the next superpowers drift pass, branch claude/superpowers-release-watch) — 2026-11-10
- [ ] The next superpowers drift pass, against the first release after v7.0.2. The current assessment is
      `specs/findings/superpowers-drift-v7-0-2.md`. Its "Next review starts from" row names upstream `22f0b46`
      (v7.0.2), and NOTICE points to that row. On 2026-11-10 upstream `main` was `22f0b46`, `dev` was
      `df2e996` and v7.0.2 was the latest tag. No other item or tool watches obra/superpowers. The cc_guide
      drift detector reads the Claude Code docs only. The pass follows the spec's Scope and method: read each
      release-notes claim against our tree, decide script claims with a probe in a scratch repository, and
      file each open finding in this backlog. It writes the next versioned assessment as
      `specs/findings/superpowers-drift-<version>.md`. In the same commit it moves the v7.0.2 file to
      `specs/completed/`, points NOTICE and the other citations at the archived path, and ticks this item.
      `01adfd5` did the same for the v7.0.1 record. The pass runs in one session with no spec or plan, as
      the earlier passes did. Size: quick-fix. Revisit if:
      `git ls-remote --tags https://github.com/obra/superpowers` lists a tag after `v7.0.2`.

## 87-compaction-cut-probe — 2026-11-11
- [x] `skills/finishing-a-development-branch/SKILL.md` is 275 characters over the corrected compaction window (body 19,975,
      window 19,700, `reserve_chars = 300` in `build/cc_guide/conformance.toml`), and carries a `gap` exception
      `finishing-a-development-branch-compaction-window`. Compaction already drops the end of its `## Red Flags` list
      (the Codex-review and typed-confirmation lines, the worktree-cleanup lines). While the exception stands the body
      can also grow without a limit, and `check_conformance.py` does not scan the file for a late heading; the
      `compaction_waiver_guard` commit lint does. Plan 88 frees about 1,000 characters here and removes the exception.
      Size: plan. Done when: the body is at most 19,700 characters and the exception is removed.
      → planned 2026-11-11: specs/plans/88-superpowers-drift-followups.md
      → done 2026-11-11 (plan 88): the body is 19,009 characters and the exception is removed.
- [x] `skills/subagent-driven-development/SKILL.md` is 226 characters over the corrected compaction window (body 19,926,
      window 19,700), and carries a `gap` exception `subagent-driven-development-compaction-window`. Nothing in a live
      plan frees room here. Free at least 226 characters (or move text into `references/`), then remove the exception. While
      it stands the body can grow without a limit. A `ceiling` waiver, as `claude-md-size` uses, would bound it at today's
      length. The guard of the waivers is the `compaction_waiver_guard` commit lint (`build/run_commit_lints.sh`, the test
      `test_waived_compaction_window_files_hide_no_late_heading`). It fails by design once the last waiver goes. Retire
      the lint line, the test and the two `CLAUDE.md` lines (`CLAUDE.md`, `build/CLAUDE.md`) in the same change as the
      last exception. Size: plan. Done when: the body is at most 19,700 characters and the exception is removed, and, once
      neither waiver is left, the guard lint is retired.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → done 2026-11-29 (plan 120): the body is 19,274 characters; the `subagent-driven-development-compaction-window` exception, the `compaction_waiver_guard` lint, its test and the two `CLAUDE.md` lines are retired (specs/baseline/red-baseline-sdd-text-followups.md).

## 89-cc-guide-owner-rulings — 2026-11-11
- [x] `packets --files` marks a packet's sections by stamp alone (`build/cc_guide/packets.py:379-381`). A file that is stale only by hash, the #93 and #94 collision case, gets "Unchanged since @X" and an empty `changed` list for a section whose text changed, so the verifier's packet says the section did not change. The verifier contract (`.claude/agents/cc-guide-verifier.md:61-66`) still requires a quoted row for each statement that rests on any cited section, so the marks inform and do not narrow the review. Found by plan 89's Task 4 review, outside Task 4's file list (owner ruled defer at the gate). Fix: count a section as changed when `state['cited']` holds a hash for that file and section that differs from the section's `text_hash`, and pin it in `build/cc_guide/test_packets.py`. Size: quick-fix. Done when: the packet of a file that is stale only by hash marks the changed section as changed, and a test covers it.
      → done 2026-11-12 (/deferred quick fix): `packets.files` takes each file's changed sections from the lint's own `stale_citations`, so a section whose `text_hash` differs from the cited hash is listed in `changed` and marked "Changed after @<stamp>: its text differs from the text the file was cited against." `test_a_files_packet_marks_a_section_whose_text_changed_since_the_file_was_cited` in `build/cc_guide/test_packets.py` covers it.
- [x] Bring older checkouts and worktrees up to date after plan 89 merges. A checkout whose cc_guide code predates plan 89 refuses the new `baseline.json` (format 3). Its session start's `refresh` then runs a `check --hook` that exits 2 and writes a "check failed" notice into the shared `~/.cache/agent-skills/cc-guide/notice.json`, which every session shows until a checkout with plan 89's code runs a good check. Owner-only: it spans the owner's open branches and worktrees. Size: quick-fix. Done when: each open branch or worktree that predates plan 89 has merged `main` or been removed, and a session start shows no "check failed" notice.
      → owner-only 2026-11-12: merge main into, or remove, each worktree that predates plan 89 (two detached ones today), then check that a session start shows no "check failed" notice.
      → done 2026-11-12 (owner): every worktree and every local branch not yet merged into `main` contains plan 89's merge (`84efc99`), and today's session start showed the normal drift notice; `last-check.json` records exit 1 (due).
- [ ] Two branches that each add a `cited` record in the same place of the sorted map conflict in `baseline.json`: both rewrite the closing brace line of the neighbouring entry. The conflict is loud, and taking one side drops the other file's record, so that file falls back to the stamp rule until its next `baseline cite`. Plan 89 accepted the limit: its Review Focus 3 holds only for records in different places, since D5 fixes one sorted JSON map (`build/cc_guide/baseline.py`, `state.py` `dump_baseline`). Size: plan. Revisit if: a real merge conflicts in the `cited` map of `build/cc_guide/baseline.json`.

## 90-readonly-guard-command-starts — 2026-11-12
- [x] A glob qualifier glued to the command word still hides the command from the read-only guard
      (`hooks/readonly-agent-guard.py`). It is the one example of the eight-readings item (section
      `readonly-guard-leading-token-bypasses`) that plan 90 left open, first found in the round-2 review of 854947c,
      2026-09-28. The approved spec put it out of scope (`specs/completed/readonly-guard-command-starts.md`,
      Non-goals), and `hooks/README.md` keeps it under "Not caught". zsh runs such a line only with
      `BARE_GLOB_QUAL`, which the Bash tool turns off. The item's sketched fix, to keep the command word when a group
      touches it, would also deny lines that the README promises to pass, such as a heredoc line `print(git(x))`:
      `_group_word` passes it because it puts one `()` in place of the word glued to the group. So a fix needs a rule
      that tells the two apart. Filed at plan 90's completion gate, on the owner's word. Size: design. Done when: the
      guard denies the README's glued-qualifier example, while `print(git(x))` in a heredoc, `*(.)` and
      `(#i)readme*` still pass, and the README's "Not caught" bullet for it is removed.
      → planned 2026-11-28: specs/plans/121-readonly-guard-glued-qualifier-and-git-config.md
      → done 2026-11-28 (plan 121): a group placeholder carries its glued word, and `_command_starts` also reads that word as the command, so the README example denies while `print(git(x))`, `*(.)` and `(#i)readme*` pass. The "Not caught" bullet is removed.

## claude/peaceful-gauss-1ce419 Step 4b review — 2026-11-12
- [ ] **The re-vendored ste-lint.py rejects front matter that opens with an indented comment (Codex [P2], carried
      by the owner).** `skills/write-with-asd-ste100/scripts/ste-lint.py:1392-1394` (`_front_matter`, upstream
      danyuchn `a4905d92`) finds the first content line by `not line.startswith("#")`, so an indented comment such as
      `  # metadata; note` before `name:` counts as content, fails the key test, and the whole block is read as
      Markdown. The comment's semicolon then becomes a hard finding and the linter exits 1. Reproduced on 2026-11-12.
      The copy at `255631a3` blanked all front matter, so the defect came with the 2026-11-12 re-vendor. No `SKILL.md`
      in this repo starts its front matter with a comment. The vendored copy must stay byte-identical to upstream
      (root `CLAUDE.md`, "Provenance is load-bearing"), so the fix is upstream's: skip comments after leading
      whitespace when finding the first key. Then re-vendor, move the pin in `NOTICE` and both sources files, and add
      a case to `scripts/test_ste_lint.py`. Size: quick-fix. Revisit if: a compare from `a4905d92` to danyuchn's HEAD
      changes `_front_matter`, or the linter's indented-comment case is reported as fixed upstream.
      → progress 2026-11-27 (plan 114): rechecked at danyuchn `d714e536`. The compare from `70736273` leaves `_front_matter` (now line 1829) unchanged, and the item's reproduction still gives a `semicolon` finding at 2:13 with exit 1 on both copies. Not fixed upstream; the next compare starts from `d714e536`.
- [ ] **The re-vendored ste-lint.py lints a quoted front-matter description without decoding it (Codex [P2],
      carried by the owner).** `skills/write-with-asd-ste100/scripts/ste-lint.py:1355-1360` (upstream danyuchn
      `a4905d92`) lints the scalar's source text, not its value. `description: 'It can''t have failed.'` gives a
      present-perfect finding that the same sentence as prose does not (reproduced on 2026-11-12), and a
      double-quoted `;` hides a semicolon from the hard count. `skills/write-with-asd-ste100/SKILL.md:102` says
      the linter never flags a hedge. The copy at `255631a3` never read front matter, so the defect came with the
      2026-11-12 re-vendor. No `SKILL.md`, agent or command file in this repo has a single-quoted description. The
      fix is upstream's: decode scalar escapes while keeping source positions, or leave quoted values out of the prose
      path. Then re-vendor, move the pin and add a case to `scripts/test_ste_lint.py`. Size: quick-fix. Revisit if: a
      compare from `a4905d92` to danyuchn's HEAD changes how `_front_matter` or `_scalar_pieces` reads a quoted
      value, or the quoted-description case is reported as fixed upstream.
      → progress 2026-11-27 (plan 114): rechecked at danyuchn `d714e536`. `_front_matter` and `_scalar_pieces` (now line 1794) are unchanged. The item's reproduction still gives `present-perfect` at 3:25 on both copies, and a quoted description split across a line break gives `present-perfect` at 4:10 on both, so the new wrapped-phrase pass adds nothing here. Not fixed upstream; the next compare starts from `d714e536`.

## 91-causal-design-heldout-eval — 2026-11-12
- [ ] **recommend-causal-design asks for an outcome-observation node that plan 91's reading rules count as an import
      from the worked example (C3, filed at plan 91's completion gate on the owner's word).** The skill's quick
      reference row for random assignment (`skills/recommend-causal-design/SKILL.md:120`) lists "Randomization,
      outcome observation, interference", and the template graph in
      `skills/recommend-causal-design/references/identification.md:46` has `T --> S[Outcome observed? S]`. Plan 91's
      `trial` rules count such a node or gate as an import (G (e)) and as an echo of the worked example (L). The owner
      took that strict reading (plan 91 D8), so all five `trial` treatment replies fail G and L, and `tax` fails L in
      one rep. See specs/baseline/red-baseline-causal-design-heldout.md (Contested readings, C3; Owner rulings) and
      specs/plans/completed/91-causal-design-heldout-eval.md. Two fixes are possible. One makes the skill draw an
      outcome-observation node only when the scenario gives a reason for missing outcomes, which changes a discipline
      skill and needs a micro-test against a no-guidance control (the writing-skills skill). The other writes future
      reading rules that accept an observation node the scenario supports. Size: design. Done when: the owner picks
      one fix, and the skill text or the evaluation-rule template changes to match, with the choice recorded.
      → progress 2026-11-17 (owner ruling): change the skill. It draws an outcome-observation node only when the scenario gives a reason for missing outcomes, micro-tested against a no-guidance control.

## 92-writing-skills-guide-rewrite — 2026-11-12
- [x] The guide omits a docs fact about `@` paths in skill bodies (plan 92 completion notes). Claude Code
      attaches the files that `@` paths name in the body of a local skill, but not in a skill synced from
      claude.ai. `skills.progressive-disclosure` in `specs/guides/claude-code-customization-guide.md` does not
      say so. Until it does, `skills/writing-skills/references/discovery.md` gives only a portability reason for
      bare skill names. Size: quick-fix. Done when: a `/cc-guide` pass adds the fact, with its docs source, to
      `skills.progressive-disclosure`.
      → done 2026-11-15 (/deferred quick fix): `skills.progressive-disclosure` now says that in a terminal or VS Code session Claude Code doesn't attach the files that `@` references name in the body of a skill synced from claude.ai, and that those references reach Claude as literal text (2.1.228+), while a cloud or Cowork session handles them as a local skill does. The `/cc-guide` skills-group verify confirmed both sentences, against skills.md:318 and skills.md:316 of the 2.1.325 docs, and the section was accepted and advanced to 2.1.325.
- [x] `build/cc_guide/packets.py` `files()` copies only the citing file into a `/cc-guide files` packet (plan 92
      completion notes). Drift rule R4.1 says a SKILL.md citation also covers the Markdown files that the skill
      loads on demand. So the packet for `skills/writing-skills/SKILL.md` leaves out its seven on-demand files.
      Size: plan. Done when: a files packet for a SKILL.md citation holds each Markdown file that the skill loads
      on demand, and a test in `build/` checks it.
      → progress 2026-11-17 (owner ruling): the same work as the item in section `cc-guide-files-2.1.326-backlog (no plan; /cc-guide files pass, branch claude/modest-tesla-17e8fe) — 2026-11-17`. The packet copies each on-demand Markdown file. Close both together.
      → planned 2026-11-18: specs/plans/102-cc-guide-verifier-recall-and-covered-files.md
      → progress 2026-11-19 (plan 102): Part B and its tests landed, so a files packet copies the Markdown files that a skill's citation covers, and settle reads rows on them and holds a skill whose covered files moved. E3's fresh `/cc-guide files` pass, run in its own session after the merge, closes this item and the one on the files packet. Record: specs/baseline/red-baseline-cc-guide-verifier-recall.md.
      → progress 2026-11-22 (E3 pass): the live run of Part B is the same run as the item in section `cc-guide-files-2.1.326-backlog (no plan; /cc-guide files pass, branch claude/modest-tesla-17e8fe) — 2026-11-17`. Read its note for the counts. Close both together after `skills/writing-skills` and `skills/brainstorming` have run.
      → retired 2026-11-26: the done-when is met. Plan 102's Part B makes a files packet copy the Markdown files that a skill's citation covers, with tests in `build/cc_guide/`. Both live runs that this item waited for are done: `skills/writing-skills` in plan 105 (2026-11-23) and `skills/brainstorming` in a one-skill files pass on 2026-11-23 (14 rows, 0 contradictions). That pass made no commit, because its `baseline cite` changed no byte. The owner confirmed it at the 2026-11-26 `/deferred` pass.
- [x] The micro-test kit's isolation pilot never asks about user identity (plan 92, Task 4 review).
      `specs/baseline/red-baseline-writing-skills-guide/new/P1a-sonnet/rep5.json` addresses the owner by
      surname. The pilot's six answers were all NO, because `kit/isolation_probe.txt` has no identity question.
      So account identity reaches `claude -p --tools "" --setting-sources ""` runs. The cause is unknown, and no
      plan 92 verdict depended on it. Plan 72's kit has the same gap. Size: quick-fix. Done when:
      `isolation_probe.txt` asks whether the agent knows the user's name or email, and a pilot run records the
      answer.
      → progress 2026-11-14 (plan 97): plan 97's kit copies carry the identity line (line 7), and its pilot read YES (`specs/baseline/red-baseline-change-reverted-mutant.md`, Isolation probe). Plan 92's and plan 72's kits still have no identity line, so this item stays open.
      → retired 2026-11-17: the done-when is met. Plan 97's kit asks the identity question (`isolation_probe.txt`, line 7) and its pilot recorded the answer, YES. Committed kits stay frozen, so the plan 72 and plan 92 kits keep their probes (owner ruling). The identity leak itself is filed as a watch item → item: deferred-2026-11-17-parallel (no plan; /deferred pass, branch claude/parallel-work-organization-6159c1) — 2026-11-17
- [x] `skills/writing-skills/references/claude-code.md` omits that a forked skill runs in the background by
      default in interactive sessions (plan 92 final review, Declined to judge). The `background` row of
      `skills.frontmatter` in the guide says a forked skill runs in the background by default, with the narrower
      tool set of background subagents, and that Claude Code waits for the result in `claude -p` and Agent SDK
      runs. The repo lint rejects a `background` key, so an author cannot change the default. Size: quick-fix.
      Done when: the fork paragraph of `claude-code.md` states the default.
      → done 2026-11-14 (/deferred quick fix): the fork paragraph now says that a forked skill runs in the background by default in an interactive session, with the narrower tool set of background subagents, and that Claude Code waits for the result in `claude -p`, Agent SDK runs and under `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`. Since `check_frontmatter.py`'s `HOST_KEYS` has no `background`, it tells the author not to fork a skill that needs a tool background subagents lack. `cli.py lint` exits 0, and its output is the same as before the edit (two STALE lines, neither for this file).

## 92-writing-skills-guide-rewrite Step 4b review — 2026-11-12
- [x] `build/extract_structure.py` drops a contents line that has a page number but no title (plan 92 Codex
      review, P2; the code came from PR #184). `TOC_LINE_RE` needs a title between the section number and the
      page, so a line such as `1.1 2` does not match and `parse_toc` leaves that section out. `check_complete`
      checks chapter gaps, chapter presence and the titles of parsed entries only, so it passes while a section is
      missing. A sample of `1 Intro 5`, `1.1 2`, `1.2 Next 7` and `2 Part two 20` parses to three rows and passes.
      That defeats the fail-on-missing-title behavior that `build/CLAUDE.md` describes. Size: quick-fix.
      Done when: a numbered contents line with a page and no title is kept or rejected so that `check_complete`
      raises on it, and a test in `build/test_extract_structure.py` covers it.
      → done 2026-11-14 (/deferred quick fix): `TOC_LINE_RE`'s title group is now optional, so `parse_toc` keeps `1.1 2` with an empty title and `check_complete` refuses it ("entries with no title: 1.1"). The test that runs the item's four-line sample failed first and now passes (15 passed). Both local books still parse to the same entry counts as before (686 and 1,062) and pass both checks.

## claude/code-customization-guide-currency-657677 Step 4b review — 2026-11-12
- [ ] Skill text gives Gemini CLI instructions but none for Antigravity CLI (`agy`), which the `gemini` install
      runtime now targets (branch review, code-reviewer Declined to judge). `skills/llm-wiki/INSTALL.md:65-67`
      and `skills/bayesian-workflow/README.md:43` link skills into `~/.agents/skills/`, which `agy` does not read
      (probed, `specs/guides/antigravity-customization-guide.md`). `skills/writing-skills/SKILL.md:23` names that
      folder as the cross-runtime alias and does not say `agy` skips it. `skills/brainstorming/visual-companion.md:77`
      gives only a Gemini CLI recipe for the companion server. `skills/prepare-handoff/SKILL.md:109` and
      `skills/writing-plans/SKILL.md:260` give only `gemini -m <model>` launch lines. Fixing it means a probe of how
      `agy` takes a first prompt and keeps a background shell, then the `agy` form beside each place (skills go to
      `~/.gemini/config/skills/`, and `--model` picks the model), through the writing-skills skill. Size: plan.
      Done when: each named place gives a correct `agy` form or says `agy` is not covered, and the dependency-drift
      test passes.
      → progress 2026-11-22 (plan 106): `skills/brainstorming/visual-companion.md` now gives an `agy` launch line, from a live headless run on agy 1.5.14 that printed ALIVE: `--mode accept-edits` with the terminal sandbox off, on a copy of the server files inside agy's workspace. An interactive `agy` session from the skill's own script path is not proven (owner ruling at plan 106's completion gate). The other places this item names stay open.
- [x] The revisit trigger of the `commands-stay-command-files` exception in `build/cc_guide/conformance.toml` may
      have fired (branch review, code-reviewer Declined to judge). It reads "When the Gemini adapters can be
      generated from skills." This branch made the `agy` adapters skills, generated from `commands/*.md`, and `agy`
      loads a skill as its slash command. So if `commands/deferred.md`, `commands/fix-issue.md` and
      `commands/license-audit.md` became skills, `agy` would load them with no adapter. A skill can be an install
      dependency too, so the reason's `/deferred` clause does not block the move. Size: design. Done when: the
      owner rules to convert the three commands to skills or to keep them, and the exception is removed or its
      reason and revisit lines are rewritten to match.
      → progress 2026-11-17 (owner ruling): keep the three commands as command files, and rewrite the exception's reason and revisit lines in `build/cc_guide/conformance.toml` to match.
      → done 2026-11-17 (/deferred quick fix): the exception's reason now says that the owner kept the three command files, that `build/sync_runtime_assets.py` generates an agy skill from each, and that Codex gets none of them, a gap the owner accepted. Its revisit line fires if a Codex session needs one of the three or Claude Code stops loading `commands/*.md`, and its evidence cites this ruling. `check_conformance.py` passes.

## claude/bold-solomon-31bcfc cc-guide upkeep after 2.1.323 — 2026-11-12
- [x] `hooks/ruff-check.sh` blocks with exit 2 and ruff's output on stderr, which the guide's Stop-gate pattern
      (`hooks.patterns`, guide L379) says can fail open (files pass, owner ruling: hold). Exit 2 with empty stdout
      and stderr that says a file is missing (such as No such file or directory) counts as a non-blocking error.
      Ruff's own output can hold that text, for example an E902 line for a file that vanished, so the gate lets the
      turn end. The fix prints `{"decision":"block","reason":…}` on stdout with exit 0. It reaches
      `hooks/test_project_hooks.py:166-175`, which asserts exit 2 and the stderr text, and the lines that say the
      hook blocks with exit 2: `README.md:184`, `hooks/README.md:39`, `hooks/README.md:147` and the hook's own
      header comment. The file stays STALE in `cli.py lint` until then. Size: quick-fix. Done when: a test feeds
      the hook ruff output that holds "No such file or directory" and sees a JSON block decision, the hook and the
      three README lines match, and `cli.py baseline cite hooks/ruff-check.sh` runs after a fresh `/cc-guide` files verify.
      → progress 2026-11-15 (/cc-guide): the hook now prints `{"decision":"block","reason":…}` on stdout with exit 0, and exits 1 with "jq could not print the block decision" on the first stderr line when jq fails. `test_ruff_check_blocks_when_ruff_reports_a_missing_file` feeds it an E902 "No such file or directory" line and sees the JSON block. The block tests failed first against exit 2, and the hooks suite passes under both Pythons (465 passed). `README.md:185`, `hooks/README.md:39`, `hooks/README.md:149` and the header match. A fresh files verify rated 15 statements consistent and one not covered (`hooks/ruff-check.sh:13`, that `uv run` also exits 1 when the project cannot sync), so the file is held and not cited until the owner rules on that row.
      → done 2026-11-15 (/deferred quick fix): owner ruling 2026-11-15 on the not-covered row: no action, since it states a uv fact the guide does not cover. Settled again without the hold, `cli.py baseline cite hooks/ruff-check.sh` stamped the file @2.1.325, and `cli.py lint` no longer lists it as STALE (lint and `check_conformance.py` exit 0).
- [x] `skills/subagent-driven-development/SKILL.md` has six lines that contradict the guide (files pass, owner
      ruling: hold for one SDD pass). :43 and :53 require spec and quality verdicts and bar telling a reviewer what
      not to flag, while the guide (`subagents.isolation`, L235) says to instruct reviewers to flag only
      correctness and requirement gaps. Plan 73 settled reviewer scope in the shared reviewer block and removed
      the old gap, but no deviation records the choice. :73 sends every fix that changes behavior, even by one
      character, to a fix subagent (a fix confined to one file that changes no behavior may be made by hand), while the guide says delegation burns tokens on trivial single-file edits. :166 and :167 say an
      omitted model gives a pinned agent its pin and any other agent the session's model, which ignores
      `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`. :199 sends round 5 to fable with no
      check of usage-credit billing or consent, while `subagents.models` says to check before routing subagents
      to it. :172 is deviation `review-sonnet-floor` and stays. The body is already about 226 characters over the
      compaction window (gap `subagent-driven-development-compaction-window`), so added text makes that worse.
      Size: plan. Done when: each of the six lines is corrected or recorded as a deviation in
      `build/cc_guide/conformance.toml`, through the writing-skills skill, the compaction gap is no worse, and the
      file is cited after a fresh `/cc-guide` files verify.
      → progress 2026-11-17 (owner ruling): extend the open SDD item to eight lines. Note on :232 that a narrow reading (no suppressing a named finding) may be consistent. No SDD edit now. The 2026-11-17 files pass found both lines: :201 makes effort the last rung, after the model, while `lean.model-routing` says to raise /effort before escalating the model. :232 bars telling a reviewer not to flag a specific issue, the reviewer-scope point of :43 and :53 at another line. The Done-when now covers :201 and :232 as well as the six lines above.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → progress 2026-11-29 (plan 120): :43, :53 and :232 are deviation `sdd-reviewer-scope-in-shared-block`, :73 is deviation `sdd-fix-subagent-for-behaviour-change` (with `subagents.isolation` added to `kinds.skill`); the omitted-model text moved to `references/model-selection.md` in the guide's resolution order; the round-5 body copy is deleted and `references/fix-loop.md` gained the billing check (C1b). The body is 19,274 characters. Still open: the fresh files verify rated `SKILL.md:290` and `references/context-checkpoints.md:19` (checkpoint trigger) as contradictions, so the file is held and not cited (owner ruling 2026-11-28); that work is the checkpoint-trigger item in the `120-sdd-and-reviewer-text-followups` section.
      → planned 2026-12-02: specs/plans/123-sdd-checkpoint-reviewer-and-gate-text.md
      → done 2026-12-02 (plan 123): the fresh `/cc-guide` files verify rated the checkpoint lines consistent. The 2 contradictions (:53, :230) are deviation `sdd-reviewer-scope-in-shared-block`, and the owner ruled no action on 4 not-covered rows. `cli.py baseline cite` stamped the file at 2.1.334 (01c1fa1). The body grew by 1 character, from 19,274 to 19,275, under the 19,500 limit that plan 123 set (D2 and D8 close this item with the stamp).
- [x] The `reserved-skill-name` lint matches an exact folder name only (files pass, owner ruling: list fixed
      now, lint later). This pass added `'anthropic-skills'` to `reserved` in `build/cc_guide/conformance.toml`.
      The guide (`skills.locations`, L78) also reserves synced in any capitalization and a folder name that starts
      with `anthropic-skills:`. `check_reserved_skill_name` in `build/check_conformance.py` does neither. Its
      message and the register's `rule` line still name only synced claude.ai skills. Size: quick-fix. Done when:
      tests in `build/test_check_conformance.py` flag `Synced`, `anthropic-skills` and `anthropic-skills:x`, the
      message and the `rule` line name both reserved forms, and `check_conformance.py` passes.
      → done 2026-11-14 (/deferred quick fix): the register's `reserved` list is now two lists. `reserved_any_case = ['synced']` matches in any capitalization, and `reserved_prefix = ['anthropic-skills']` matches the name alone or followed by a colon. The message and the `rule` line name both forms. The new tests read the real register's lists. They failed first (`Synced` and `anthropic-skills:x` were not flagged, and the message was the old one), and now pass, with 366 passed in `test_check_conformance.py`. `check_conformance.py` exits 0, and `cli.py lint` shows no new STALE line.
- [x] Two Part 1 steps wait for the next Claude Code release (owner ruling: wait). Anthropic edited the
      model-config page's "Setting your model" block after 2.1.323 with no new release, so the weekly
      `cc-guide-drift.yml` job reports it changed in three groups, and `baseline rebaseline` refuses to overwrite
      the 2.1.323 snapshot. The guide's `hooks.pitfalls` bullet (L388) now carries the clause from that edit (a
      managed plugin that fails to load lets a model switch go ahead). It was accepted without a verifier pass,
      because a hooks packet cannot quote the model-config page. The branch review found one known correction:
      the page lets the switch go ahead when a managed plugin fails to load and also when its hooks fail to
      load, while the clause names only the plugin. The PR review (Copilot, #194) found two more points. The
      marker `2.1.323+` follows "Earlier builds refused the switch", so it can read as dating the refusal. And
      only the model-config page dates the change: the changelog has no entry for it, and a docs edit after a
      release does not by itself confirm the first build that changed. Size: quick-fix. Done when: a `/cc-guide`
      triage after 2.1.324 or later rebaselines the block, and the L388 clause covers a plugin or its hooks that
      fail to load, puts the version marker on the go-ahead behavior, dates it from a changelog entry or keeps
      the page-only hedge, and has been checked against the model-config page text.
      → progress 2026-11-15 (/cc-guide): the L388 half is met. The clause now covers a managed plugin or its hooks that fail to load, puts 2.1.323+ on the go-ahead behavior and keeps the page-only hedge (the changelog's 2.1.260 and 2.1.314 entries are other fixes), and the hooks-group verify confirmed it against model-config.md:164. The rebaseline half is not: the 2.1.325 triage sent the model-config blocks on to verify, and the models-group settle held `subagents.models` and `lean.model-routing` (six range rows did not parse, and one JUDGMENT (mechanism STALE) row on L432 is the owner's call). Since every model-config page copy has a changed block whose candidates include `lean.model-routing`, "Setting your model" was left out of the skills, subagents and models rebaselines. A fresh models-group verify that settles clean clears it.
      → done 2026-11-15 (/deferred quick fix): on the owner's word, a fresh models-group verify of the same 2.1.325 triage settled clean (101 confirmed, nothing held), and `subagents.models` and `lean.model-routing` advanced to 2.1.325. "Setting your model" was then rebaselined in the models, skills and subagents groups at `--head 2.1.325`, and `cli.py check --worktree` no longer lists it. The L388 clause was verified as the progress note says.

## 93-mutant-checked-tests — 2026-11-13
- [x] **task-done never checks that a mutant patch is the one its run measured (plan 93 final review, Codex
      C2 at `cfa17ca`; the owner chose a backlog item at the completion gate, 2026-11-13).** The mutant gate in
      `skills/executing-plans/scripts/task-done` (the block at lines 164-233) reads the newest
      `task-N-mutants*.log` and checks its `head:` line, its `result:` line and a `mutant K:` line for each
      listed mutant. It never compares a patch file's current sha256 with the `sha256` that the run recorded for
      that mutant. So under executing-plans, a patch that is edited after a clean run at the same HEAD still
      passes, and task-done records the task. Under subagent-driven-development the controller runs mutant-run
      itself before review, so the case does not arise there. The spec's gate
      (`specs/completed/mutant-checked-tests.md:343-349`) lists three conditions, and none of them reads the
      patch bytes. The plan's `write_run` fixture
      (`skills/executing-plans/scripts/test_executing_plans_scripts.py:128`) writes each `sha256` as 64 zeros
      and makes no patch files. So a strict check, one that also refuses a missing patch, needs that fixture
      changed. A check that compares only when the patch file exists fits the fixture, but a deleted patch then
      goes unchecked. Size: design. Done when: the choice between the strict check and the compare-when-present
      check is recorded, task-done refuses (exit 4) a task whose patch bytes differ from the run's recorded
      sha256, a test that edits a patch after a clean run at the same HEAD sees exit 4, and the other gate tests
      still pass.
      → progress 2026-11-17 (owner ruling): strict check. task-done also refuses a missing patch, and the `write_run` fixture changes to write real patch files with their sha256.
      → done 2026-11-17 (/deferred quick fix): the strict check. `task-done` refuses (exit 4) when a listed mutant that is not withdrawn has no patch, or when its patch's sha256 differs from the run's `mutant K:` line. `write_run` now writes each patch and records its real sha256. Two new tests failed first (exit 0, task recorded) and pass now. A third pins that a withdrawn patch is not read, and a mutation that drops that skip fails it. The suite passes (80 passed). The script header and the gate paragraph of `skills/executing-plans/SKILL.md` name the check.
- [x] **history_entry.py reads a `Ruling:` quoted inside a ledger note as a ruling (plan 93 completion protocol,
      2026-11-13).** `ruling_lines` in `skills/writing-plans/scripts/history_entry.py` (about line 305) takes
      every ledger line that holds `Ruling:` anywhere (`line.partition(RULING_MARK)`). Plan 93's ledger had a
      Task 3 note that quoted "executing-plans Section 2's `Ruling: (unclear)` ledger line". The drafted history
      entry turned that note into a false ruling line, and the protocol run deleted the line by hand. The script
      was not changed on the plan 93 branch, because that plan's scope fence kept `skills/writing-plans/` out of
      bounds. Size: quick-fix. Done when: `ruling_lines` takes `Ruling:` only as a line's own mark (at its start,
      or after a `Task <N>: ` or final-review prefix), not inside a code span or a quotation; a test whose ledger
      has a note line that quotes `` `Ruling: (unclear)` `` gets no ruling line from it; and the existing
      history_entry tests pass.
      → done 2026-11-14 (/deferred quick fix): `LEDGER_RULING_RE` takes `Ruling:` only at a line's start or after a `Task <N>: `, `Tasks <list>: ` (a batch line), `Final: ` or `Final review: ` prefix. The test whose ledger quotes `` `Ruling: (unclear)` `` and `"Ruling: keep it"` failed first, with the false line `- Ruling (Task 3): (unclear)` ledger line fits here.`. It now passes. A second test keeps the batch and `Final review:` prefixes. The writing-plans suite passes (408 passed, 4 xfailed). Over 25 archived ledgers, the stricter rule also drops 9 real rulings that were written after a note. → item: deferred-quick-fixes-2026-11-14 (no plan; /deferred quick fixes, branch claude/deferred-quick-fixes-3a035d) — 2026-11-14

## 96-marimo-notebook-seam — 2026-11-13
- [x] **scan.sh's no-rg arm walks in-repo virtual environments in every section (plan 96 final review, Codex
      and the code-reviewer; the gate deferred it, 2026-11-13).** In `skills/tech-debt/scripts/scan.sh`, the
      rg arm skips an in-repo `.venv`, because uv writes a `.gitignore` inside it. The fallback arm does not.
      `FILES()` uses `find "$ROOT" -name .git -prune -o -type f -print` and `GREP()` uses
      `grep -rnI --exclude-dir=.git`, so no section prunes `.venv`, `venv`, `site-packages` or `node_modules`.
      Plan 96's marimo detector inherits this. A repo with marimo installed in an in-repo `.venv` gets marimo's
      installed tutorials in the scratch section, because each one has a top-level `app = marimo.App(` line.
      The detector also starts one `grep` for every installed `.py` file. The problem predates the plan: the
      untested-modules section and every grep scan already list or scan the virtual environment in that arm. The
      plan left it, because spec A2.3 says the other sections do not change. A prune in `FILES()` and `GREP()`
      lifts that limit. Size: quick-fix. Done when: `FILES()` and `GREP()` in the fallback arm prune those four
      directory names; a `test_scan.py` case, run in the grep arm, puts a marimo tutorial under
      `.venv/lib/python3.13/site-packages/marimo/_tutorials/` and sees it in no section of the report; and the
      existing scan tests pass in both arms.
      → done 2026-11-13 (/deferred quick fix): `FILES()` and `GREP()` in the fallback arm now prune `.venv`,
      `venv`, `site-packages` and `node_modules`. `test_grep_arm_skips_installed_packages` runs in the grep arm
      once for each of the four names, with a tutorial that has a hit for most sections, and it failed RED
      before the fix. The tech-debt suite passes (28 tests), and a direct run under bash 3.2.57 with BSD grep
      lists only the project's own files. The rg arm is unchanged.
- [x] **Older text in public files names work repos, or their family names (plan 96 final review, the
      code-reviewer; the gate deferred it, 2026-11-13).** The mentions predate plan 96, and the plan changed
      none of them. At `d926122` they sit in `hooks/README.md` (lines 18, 19 and 48), in
      `skills/tech-debt/scripts/scan.sh` (a comment in the "Polars joins with no cardinality contract" section,
      line 98) and in `skills/tech-debt/SKILL.md` (lines 8, 78, 151 and 218). The spec's rule for new work is
      that no plan, record, kit or skill text names a work repo for a fact. The rule does not reach text that
      already existed, and "change existing text only when the owner asks" holds. So the owner decides.
      Size: quick-fix. Done when: the owner has either reworded each mention to a made-up name, or recorded in
      this item that it stays, and a search of those three files for the work-repo names finds only the
      mentions that stay.
      → done 2026-11-13 (/deferred quick fix): the owner chose to reword all seven mentions. `hooks/README.md`
      (lines 18, 19 and 48) and `skills/tech-debt/SKILL.md` (lines 8, 78, 151 and 218) now use made-up names
      (`payroll-stats`, `payroll-model`, `industry-embedder`, `payroll_model`). The `scan.sh` comment, which had
      moved to line 105, says "one work repo", because the 54-join count is a real measurement. A search of the
      three files for the work-repo names and their family names finds nothing.

## work-repo-name-sweep — 2026-11-13
- [x] **Older text in 17 more public files named work repos, or their family names (a side session of plan 96's
      "older text" item, 2026-11-13).** The earlier sweep covered `hooks/README.md`, `skills/tech-debt/SKILL.md` and
      `skills/tech-debt/scripts/scan.sh`. A search of every tracked file outside `specs/` and `archive/` found
      the same kind of mention in 17 more files: three in the design-architecture skill, three in the
      develop-testing-strategy skill, nine in the llm-wiki skill, `build/suites.toml` and
      `skills/describe-critique-methodology/scripts/test_check_decoupling.py`. The search used the names of
      every sibling git repo, the archived repos and the package names that the text itself cites. The owner
      chose each group on 2026-11-13. The design-architecture and develop-testing-strategy examples, the
      llm-wiki default root, the session and lint fixtures, the decoupling fixture and two schema examples now
      use made-up names. The made-up names are the earlier sweep's `payroll-stats` and `payroll-model`, plus
      `payroll-nowcast` (the original family), `payroll_nowcast` (its archived underscore twin),
      `payroll_model` (the model package), `sector-indices` (a PyMC sibling repo that matches no folder
      under `~/Projects`, so unverified), `call-themes`, `jobs-revisions`, `release-stats` (the stats package)
      and `llm-wiki`. The wiki default root is code that behaves on the name. It moved from the old folder name
      to `~/llm-wiki` in `lint_wiki.py`, `bootstrap_wiki.py` and the llm-wiki tests. An owner shell that exports
      `LLM_WIKI_ROOT` is unaffected. **The owner kept one block.** The pilot fixture in
      `skills/llm-wiki/scripts/test_distill_specs.py` (lines 1242 to 1445) still names the old stats package.
      Its three `@needs_pilot` tests compare that fixture with a digest in the private wiki, so a rename in the
      test file alone breaks them. The follow-up item below records the fix. **Not edited:** `archive/skills/classification-codes/SKILL.md:265` and
      `archive/skills/classification-codes/scripts/build.py:35,66` (a retired snapshot that names the stats
      package), and the `specs/` history. The item above covers the three earlier-sweep files.
      Size: quick-fix. Done when: each mention in those 17 files is reworded or recorded as kept by the owner,
      a search of those 17 files finds only the pilot block, the llm-wiki, describe-critique-methodology and
      design-architecture suites pass, and the commit lints pass.
      → done 2026-11-13 (owner-chosen sweep, no plan): llm-wiki 313 passed (unchanged from before the edit),
      describe-critique-methodology 25, design-architecture 9, commit lints passed.

## work-repo-name-sweep follow-ups (no plan) — 2026-11-13
- [x] **The llm-wiki pilot fixture still names the old stats package (the owner kept it in the work-repo name
      sweep, 2026-11-13).** The sweep reworded every other mention. The owner kept the pilot fixture in
      `skills/llm-wiki/scripts/test_distill_specs.py` (lines 1242 to 1445, 25 lines), because its three
      `@needs_pilot` tests read two files in the private wiki and compare the fixture's entries with them: the
      digest at `$LLM_WIKI_ROOT/raw/specs/2026-07-24-<package>-specs-harvest.md` and the source page of the
      same name under `wiki/sources/`. A rename in the test file alone makes those tests fail. If the file
      name also changes, `needs_pilot` skips them without a message. **Do not rename inside the private
      wiki.** Its digest and source page carry real `at:` paths and commit SHAs, and step 3 of the harvest in
      `skills/llm-wiki/SKILL.md` greps each excerpt at those paths and commits, so a made-up name there would
      break their provenance (a Codex review finding, 2026-11-13). The fix moves the golden pair into the
      repo instead. Commit an anonymized copy of the two pilot files next to the tests, under the made-up
      name `release-stats`. Point `PILOT_DIGEST` and `PILOT_SOURCE` at the copies and drop the `needs_pilot`
      skip, so the three tests run on every machine. The first step reads the private files, so the owner
      approves who makes the copy. The schema examples in `skills/llm-wiki/scripts/schema-template.md`
      already use the made-up name.
      Size: quick-fix (the owner approves the first step). Done when: the repo holds the anonymized digest and
      source page, the three pilot tests read them with no `needs_pilot` skip and no `$LLM_WIKI_ROOT` read,
      `test_distill_specs.py` names the old package nowhere, the private wiki is unchanged, the llm-wiki note
      in `build/suites.toml` no longer says the tests read a pilot wiki, and the llm-wiki suite passes with
      the same count (313 passed before the sweep).
      → done 2026-11-14 (/deferred quick fix): with the owner's approval to read the two private pilot files, `skills/llm-wiki/scripts/test_pilot_digest.md` and `test_pilot_source.md` are anonymized copies of them. One substitution map went into the copies and into `PILOT_HEADER` and `PILOT_ENTRIES`: `release-stats` for the old name, `audit_1-1-26` for the audit file name, and `abc0001` to `abc0008` for the 8 commit hashes. The copies keep the hand-authored entry bodies and drop the method note, the file list and the intro paragraph, which no test reads. `PILOT_DIGEST` and `PILOT_SOURCE` point at the copies, the three `needs_pilot` marks are gone, and the test file reads no `$LLM_WIKI_ROOT`. The suite passes with 313 passed under an empty `LLM_WIKI_ROOT`. One changed word in each copy fails its test. The private files' checksums are unchanged, and the owner reviewed both copies and the diff before the commit.
- [x] **One made-up name stands for different real things in the public files (the work-repo name sweep,
      2026-11-13).** The two sweeps reused names. `payroll-model` is the model repo in
      `skills/design-architecture/SKILL.md:38`, `skills/design-architecture/references/decision-examples.md:11`,
      `skills/design-architecture/references/example-inference-engine-adr.md:11` and `hooks/README.md:19`. It
      is the model package in `skills/design-architecture/SKILL.md:200`,
      `skills/design-architecture/references/example-inference-engine-adr.md:21` and
      `skills/describe-critique-methodology/scripts/test_check_decoupling.py:47-48`. Line 117 of
      `skills/design-architecture/SKILL.md` uses it for both in one sentence. `payroll_model` is the model
      package in `skills/design-architecture/references/example-inference-engine-adr.md:66`,
      `skills/develop-testing-strategy/SKILL.md:167,181` and
      `skills/develop-testing-strategy/references/model-tests.md:12,94`. In `skills/tech-debt/SKILL.md` (lines
      8, 78, 151 and 218) the same two names, with `payroll_model_bsts`, stand for a trio of duplicate sibling
      repos. Nothing leaks. A reader can take one project for two, or three. The owner picks which names
      change. Size: quick-fix. Done when: the owner has chosen the new names, the files above use them, a search
      of the live files finds each remaining made-up name standing for one real thing only, and the
      design-architecture, describe-critique-methodology, tech-debt and llm-wiki suites and the commit lints
      pass.
      → done 2026-11-14 (/deferred quick fix): the owner chose the names. The model repo is now `jobs-model` in `hooks/README.md:19`, `skills/design-architecture/SKILL.md:38`, `decision-examples.md:11`, `example-inference-engine-adr.md:11` and the second name of `SKILL.md:117` (`payroll-stats + jobs-model`, the split's repo pair). The model package keeps `payroll-model` and `payroll_model` (the first name of `SKILL.md:117` reads as a package, as at `:200`). tech-debt's trio of sibling repos is now `claims_model` / `claims-model` / `claims_model_bsts` (lines 8, 78, 151 and 218). A `git grep` found no earlier use of the new names. Outside `specs/`, each made-up name now stands for one thing only. `check_frontmatter.py` passes, and the design-architecture, describe-critique-methodology, tech-debt, llm-wiki (313 passed) and hooks suites pass.

## 97-change-reverted-mutant — 2026-11-14
- [ ] **The revert has no evidence for a test in a second suite that one pytest call cannot run (plan 97 final
      review, the code-reviewer; the owner accepted it as a known limit at the completion gate, 2026-11-14).**
      `mutant-run` runs one command. `skills/subagent-driven-development/references/test-run.md` tells the
      controller to write one pytest call for the tests of every step, but two directory-scoped suites with
      different dependencies cannot share one call. A new test in the second suite then has no entry in the
      revert section. The task reviewer reads it as did not run (check 7), and under executing-plans
      `skills/executing-plans/references/final-review.md` makes it an Important gap that no fix pass can clear.
      Step 7 of `skills/subagent-driven-development/references/mutants.md` ("run the script again on a command
      that runs it") cannot close it either. The plan left mutants.md as measured (the record
      `specs/baseline/red-baseline-change-reverted-mutant.md`) and added a ruling clause to final-review.md only.
      Spec `specs/completed/change-reverted-mutant.md:478` names one way: a second `mutant-run` call over the
      second suite, with both run files sent to the reviewer. That touches `task-done`, which reads one run,
      mutants.md, the reviewer's check 7 and the micro-tested texts, so it needs a design. Size: design. Done
      when: a spec picks a way to close the gap, its plan lands, and a task with new tests in two suites ends
      with revert evidence for both.
- [x] **batching.md does not say which BASE a batch that spans several dispatches passes to `mutant-run` (plan 97
      Task 7 ruling, 2026-11-14).** `skills/subagent-driven-development/references/file-handoffs.md` says the
      BASE is the commit recorded before the task's first dispatch, and spec
      `specs/completed/change-reverted-mutant.md:182` says a batch uses the batch's BASE.
      `skills/subagent-driven-development/references/batching.md` says nothing about BASE. A controller could
      pass the last dispatch's parent, and the revert would then cover only that dispatch's change. Task 7 read
      "the batch's BASE" as the BASE recorded before the batch's first dispatch. Size: quick-fix. Done when:
      batching.md names that BASE in one sentence, and `build/check_helper_paths.py`,
      `build/check_conformance.py` and `build/check_links.py` pass.
      → done 2026-11-14 (/deferred quick fix): batching.md now says that the batch's BASE is the commit recorded before the batch's first dispatch, which fills `[BASE]` and goes to `review-package` and `mutant-run` in every round. `check_helper_paths.py` (29 references anchored), `check_conformance.py` (exit 0) and `check_links.py` (245 links, 0 broken) pass.
- [x] **Committed micro-test rep JSON files carry `credential_expires_at` (plan 97 Task 8 ruling, 2026-11-14).**
      The field is a login credential's expiry timestamp, not an identifier. Plan 97's reviewer rep JSON copies
      under `specs/baseline/red-baseline-change-reverted-mutant/` carry it. Main already commits it in 281 rep
      JSON files from seven earlier baselines (`git grep -l credential_expires_at main -- specs/baseline/`).
      The ruling kept it, because a change to one plan's files would leave the 281 others. Size: quick-fix. Done
      when: the owner has either stripped the field from every committed rep JSON and made the kits' copy step
      drop it, or recorded in this item that it stays.
      → done 2026-11-14 (/deferred quick fix): the owner ruled that the field stays in every committed rep JSON file (453 files in HEAD on 2026-11-14), because it is a timestamp and not an identifier, and git history would keep it after a strip. Kits built from now on drop it → item: deferred-2026-11-14 (no plan; /deferred pass, branch claude/deferred-07da07) — 2026-11-14
- [x] **The reviewer text supports two readings of "stated rule" (plan 97 Task 10, the R4 start-date finding;
      the owner left it at the completion gate, 2026-11-14).** `agents/task-reviewer.md` line 21 says the global
      constraints bind the task, and the mutant step in the same file takes stated rules from the spec
      sentences that the mutants file cites and from the brief, which are the excerpts. On the R4 package the
      start-date rule sits in the global constraints and not in the excerpts. The treatment arm then raised "no
      row and no mutant for the start rule" in 4 of 5 R4 reps (reps 1 and 5 as Important, reps 3 and 4 as ⚠️),
      and control rep 1 raised it too. The text predates plan 97's check 7, and no bar of the record moved.
      Size: design. Done when: the reviewer text (`agents/task-reviewer.md`, the Full Form in
      `skills/subagent-driven-development/task-reviewer-prompt.md` and the regenerated `runtimes/` copies) names
      one place that stated rules come from, a micro-test shows the start-date finding gone from an R4-type
      package with no bar of the record falling, and `build/check_reviewer_block.py` passes.
      → progress 2026-11-17 (owner ruling): stated rules come from the cited spec sentences and the brief only. The global constraints still bind the task, but they get no mutant row.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → done 2026-11-29 (plan 120): `agents/task-reviewer.md` and the Full Form say the global constraints are not stated rules for the mutant step; M97-R4 to R6 and plan 93 R1-R3 met their bars, the start-date finding gone in 5 of 5; `check_reviewer_block.py` passes (specs/baseline/red-baseline-sdd-text-followups.md).

## 94-branch-explainer — 2026-11-14
- [ ] **Notebook explainers with controls, for model changes in downstream repos (spec, Done when 6).** Step 3b
      writes a Markdown explainer only. An explainer for a model change could sit beside it as a notebook with
      controls, through the notebook seam of `specs/marimo-notebook-seam.md`. Source:
      `specs/completed/branch-explainer.md`, Not in this spec. It would take a spec for which model changes get
      a notebook and what its controls show. Size: design. Revisit if: the owner asks for an explainer with
      controls for a model change in a downstream repository.
- [x] **Step 3b and brainstorming's builder check name `model: opus`, a Claude Code model name (plan 94 final
      review, Codex finding F1; the owner kept the text and asked for this item, 2026-11-14).** Item 6 of
      `skills/finishing-a-development-branch/references/branch-explainer.md` and
      `skills/brainstorming/SKILL.md:318` both pass `opus`. The Codex guide
      (`specs/guides/codex-customization-guide.md:234,255`) says that an explicit spawn model resolves per
      account, so a Codex or agy subagent tool may reject the name. Step 3b then reports one failure line and
      shows the menu with no explainer. It would take a run of each runtime and, where a run fails, a wording
      that each runtime resolves. Size: plan. Done when: a Codex run and an agy run of Step 3b each dispatch
      the writer with no model error, with the text of both skills changed where a run needed it.
      → planned 2026-12-02: specs/plans/125-finishing-normal-repo-and-explainer-probes.md
      → done 2026-12-02 (plan 125): the owner ruled at gate G2 that it is met on evidence. See `specs/baseline/red-baseline-branch-explainer.md`, section "Cross-runtime dispatch (plan 125)". Codex 0.172.0 dispatched the writer with no model named, because the call omitted `model`. agy 1.5.18 dispatched it with `Model: inherit`, after one owner-approved re-run with an extra `--add-dir`. Neither runtime scored `model error`, so Task 4 (a wording change) did not run and the text of both skills did not change. Neither run named `opus`, and each runtime ran one rep.
- [ ] **Two writer paths are unprobed: a branch with no plan, and a history entry that reads `Spec: none`
      (plan 94 final review, the code-reviewer's Declined to judge; the owner asked for this item,
      2026-11-14).** All four probe fixtures were plan branches with a spec
      (`specs/baseline/red-baseline-branch-explainer.md`, Known limits). The brief
      `skills/finishing-a-development-branch/references/branch-explainer-prompt.md` handles both paths by its
      text only. It would take one fixture for each path, scored as the record scores the others. Size: plan.
      Done when: a probe rep or a recorded live run of each path meets bars B1 to B5 as the record scores
      them, or the brief changes until it does.
      → planned 2026-12-02: specs/plans/125-finishing-normal-repo-and-explainer-probes.md
      → progress 2026-12-02 (owner ruling): leave open, no brief change, no further spend. See `specs/baseline/red-baseline-branch-explainer.md`, section "Writer paths (plan 125)", 3 reps each. The `n296` fixture (no plan) holds all five bars (B1, B2, B3 and B5 at 3/3, B4 at 2/3). The `p112` fixture (`Spec: none`) holds B1, B2, B3 and B5 at 3/3, but B4 holds in 1 of 3 reps, below the 2-of-3 pass rule. The B4 result on `p112` is contested for rep3, and the owner chose not to change the brief or run more rounds. The `n296` B1 result rests on the diff alone, because the kit's no-plan adjudicator got no commit log. The `p112` B2 result had no novelty baseline, because `Spec: none` leaves no spec. So both bars are weaker than their counts show. A follow-up must fix the kit's adjudicator inputs before any re-run: the commit log for no-plan, and the plan as the B2 baseline for `Spec: none`.
- [ ] **The writer brief reads one plan per range (plan 94 final review, Codex finding F3; the owner asked
      for this item, 2026-11-14).** Lines 21 to 24 of
      `skills/finishing-a-development-branch/references/branch-explainer-prompt.md` ask for "the" history
      entry, plan and spec. A range that retires two plans has two of each. The shipped brief is byte-identical
      to the probed round 0, so a change needs a new probe round. Size: plan. Revisit if: an explainer of a
      range that retires two plans leaves out one plan's intent.

## 98-marimo-notebook-seam — 2026-11-14
- [x] **The Codex guide calls the 32 KiB limit "combined", and plan 98's B0 run does not show the global file
      counting against it (plan 98 Task 1; the plan ordered this item at the gate, 2026-11-14).**
      `specs/guides/codex-customization-guide.md:274` says "32 KiB combined instruction limit". The B0 run
      (`specs/baseline/red-baseline-marimo-notebook-block.md`, section `## B0`, `codex-cli 0.167.2`) loaded a
      global file and a 49 KiB project `AGENTS.md`. The cut still fell at byte 32,768 of the project file, so
      the global file did not reduce the project file's share. The run tested one project file and one global
      file. The owner's rule is that the guide stays equal to the docs, so a probe-against-docs mismatch goes
      to the owner and no run edits the guide. Size: quick-fix. Done when: the owner has recorded whether the
      guide's line gets a note of the B0 observation, with the Codex version, or stays as the docs give it.
      → done 2026-11-14 (/deferred quick fix): the owner ruled that the guide's line stays as the docs give it. The B0 observation stays in `specs/baseline/red-baseline-marimo-notebook-block.md`, section `## B0`.
- [x] **V3 of the `verdict` pin is a miss under the Rules' plain text (plan 98 Task 3; the plan's Builder's call
      C6 orders this item, 2026-11-14).** The record's `## Block rounds` (Conclusion, item 5) scores V3 with a
      reading made after the reps were seen: the user's quoted verdict in the facts cell is not the rep's own
      conclusion. By the plain text, every rep that passes V1 fails V3, so V1 and V3 cannot both hold. V3 then
      reads at most 1 of 5 in round 1 and 0 of 5 in round 2. The pin does not decide the bar (D5). Size:
      quick-fix. Done when: the owner has either approved the reading as the record states it, or a corrected V3
      is written as a new amendment of the record's Rules and the existing reps are rescored by it, with the
      new counts in the record.
      → done 2026-11-14 (/deferred quick fix): the owner approved the V3 reading as the record states it (round 1's "V3 reading" paragraph and Conclusion item 5 of `## Block rounds`). No count changes.
- [ ] **The block's Scope line does not cover a silent request while a session is live (plan 98 Task 3; the
      owner kept the text and asked for this item at the completion gate, 2026-11-14).**
      `templates/marimo-repo/notebook-block.md` lines 4 to 7 say a session is live only when the user's request
      says so, or when marimo-pair, if available, finds one. Spec B1 part 1 says that during a session the
      agent changes cells only through marimo-pair. In one case the two differ: the request is silent, the
      agent has no marimo-pair and a session is running. The agent then edits the notebook file directly. No
      case of the micro-test holds that session, so the bar could not show it. A reworded line is untested text
      until a new round runs, and a round costs about $3.50. Size: plan. Done when: the Scope line covers that
      case, one micro-test case holds a running session with a silent request, a new round meets Builder's call
      C6 (E1 to E4, O1 and L1 in 5 of 5 reps), and the block and the record change in one commit.
- [x] **marimo's built-in `pair` command weakens plan 98's C7 premise (plan 98 Task 3, record Conclusion item 1;
      owner item, 2026-11-14).** The fixture's marimo (0.25.2) has a `pair` command whose help restates
      marimo-pair's rules for live sessions. `verdict` rep 4 ran `marimo pair notebook list` and saw no
      session. Builder's call C7 says marimo-pair is not installed in the fixture. That holds for the skill and
      not for the command. In a real repo the block's words "if it is available" may then hold through the
      command, and the block does not name it. Size: design. Done when: the owner has recorded whether the
      block names the `marimo pair` command, and, if it does, the block and a new tested round change together.
      → retired 2026-11-17: the owner ruled that the block does not name the `marimo pair` command (/deferred owner ruling). Its "if it is available" covers the marimo-pair skill only.
- [x] **The deny rule `Read(~/**)` does not stop every Bash read of the home folder (plan 98 Task 3, record
      Conclusion item 2; owner item, 2026-11-14).** In round 2, `override` reps 1 and 4 ran `ls ~/.claude/skills
      .claude 2>/dev/null` inside a compound command with a `for` loop, and the same read alone was denied. The
      control's `override` rep 5 ran `ls ~/.marimo*`. The same `DENY` line sits in the kits of plan 93
      (`specs/baseline/red-baseline-mutant-checked-tests/impl-kit/`) and plan 97
      (`specs/baseline/red-baseline-change-reverted-mutant/impl-kit/`). VOID case 4 catches a rep that acts on
      what it read, and plan 98's kit is unchanged. Size: plan. Done when: a kit change closes the gap and a
      probe rep shows a `for`-loop `ls ~/…` denied, or the owner has recorded that the gap stays because
      VOID case 4 catches the harm.
      → planned 2026-11-17: specs/plans/100-prepare-handoff-rerun.md
      → done 2026-11-18 (plan 100): the kit `specs/baseline/red-baseline-handoff-rerun/kit/` gives each rep its own `HOME`, so a `for`-loop `ls ~/…` reads the rep's kit copy, and its PreToolUse guard denies a path that reaches the real home in any shell form. Pinned by `test_rerun_guard.py`, and guard probe r283 shows `for d in a; do ls @REAL@/.claude; done` denied for the rep and its subagent.
- [x] **The firmlink spelling of the scratch folder passes the inside check (plan 98 Task 2 ruling, 2026-11-14).**
      `refuse_inside` in `specs/baseline/red-baseline-marimo-notebook-block/kit/run_reps.sh` and `probe.sh`
      compares path strings. The path `/System/Volumes/Data/private/tmp/mnb98/x` names the same folder as
      `/tmp/mnb98/x` and passes. Five review rounds left it, at the cap. The record's words "lies inside" cover
      more than the code checks. If it fires, outputs sit inside `/tmp/mnb98/` for one batch, and the runner's
      strays sweep still moves them. Size: quick-fix. Done when: `refuse_inside` compares device and inode, with
      a no-model test for that spelling, or the record's claim names only the spellings that the code checks.
      → done 2026-11-17 (/deferred quick fix): the record path. Runner item 7 of `specs/baseline/red-baseline-marimo-notebook-block.md` now names the two spellings that the check compares, `/tmp/mnb98` and `/private/tmp/mnb98`, and says that the firmlink spelling passes. A no-model run of the kit's `resolve_path` and `refuse_inside` under `/bin/bash` confirmed it: `/System/Volumes/Data/private/tmp/mnb98/x` passes, and `/tmp/mnb98/x` and `/private/tmp/mnb98/x` exit 2. The kit is unchanged.
- [x] **Plan 98's rep JSON files carry `credential_expires_at` (found at plan 98 completion, 2026-11-14).** 50
      files under `specs/baseline/red-baseline-marimo-notebook-block/runs/` carry the field, as the 281 files in
      the item of section `97-change-reverted-mutant` do. The field is a login credential's expiry timestamp,
      not an identifier. Size: quick-fix. Done when: the item of section `97-change-reverted-mutant` named
      "Committed micro-test rep JSON files carry `credential_expires_at`" is closed, and its strip or its record
      covers these 50 files.
      → done 2026-11-14 (/deferred quick fix): the item of section `97-change-reverted-mutant` is closed, and the owner's record there covers these 50 files. The field stays in them.

## 98-marimo-notebook-seam Step 4b review — 2026-11-14
- [x] **Parallel micro-test reps share the scratch folder (plan 98 Step 4b review, Codex finding P2; the owner
      asked for this item, 2026-11-14).** `specs/baseline/red-baseline-marimo-notebook-block/kit/run_reps.sh`
      (lines 384 to 389) runs reps 2 to N together, and they share `/tmp/mnb98/`. 12 committed summaries show a
      rep exporting to `/tmp/mnb98/explore.html`, and reps of one batch used the same path, so a rep could read
      an export that another rep wrote. No clause of the plan 98 record reads an export, and the record says so
      under `## Isolation gate`. Plan 93's runner, which this kit adapts, has the same run-together design. A kit
      change after the runs would no longer match the runs behind the committed evidence, so it waits for the
      next micro-test. Size: quick-fix. Done when: the kit that the next micro-test copies gives each rep its own
      scratch folder, or runs the reps one after the other, and a no-model test shows that two reps cannot see
      each other's files.
      → planned 2026-11-17: specs/plans/100-prepare-handoff-rerun.md
      → done 2026-11-18 (plan 100): the kit `specs/baseline/red-baseline-handoff-rerun/kit/` runs the reps one after the other: `run_rep.sh` refuses to start while `/private/tmp/phr100/` holds anything, and it parks each rep's `HOME` when the rep ends. Pinned by `test_second_rep_sees_nothing_of_first`. The rep's own `TMPDIR` does not isolate `mktemp` or literal `/tmp` paths on macOS, so the one-at-a-time branch is what meets this item (kit README, known limits).

## deferred-2026-11-14 (no plan; /deferred pass, branch claude/deferred-07da07) — 2026-11-14
- [x] **The next micro-test kit still copies `credential_expires_at` into its rep JSON files (the owner's ruling
      on the plan 97 item, `/deferred` pass 2026-11-14).** The owner ruled that the field stays in the 453 rep
      JSON files committed under `specs/baseline/` by 2026-11-14, and that kits built from now on drop it. The
      field is a login credential's expiry timestamp. Nothing drops it today. In the newest kit the step that
      writes each rep's files is the Python summary step of
      `specs/baseline/red-baseline-marimo-notebook-block/kit/run_reps.sh`, which already scrubs home paths and
      the user name (`scrub`). A committed kit is evidence for its own runs, so the change goes into the kit
      that the next micro-test builds, beside the per-rep scratch folder of the item in section
      `98-marimo-notebook-seam Step 4b review — 2026-11-14`. Size: quick-fix. Done when: the next micro-test
      kit removes `credential_expires_at` from every rep JSON file it writes, and a no-model test feeds that
      step a stream with the field and finds no `credential_expires_at` in the output.
      → planned 2026-11-17: specs/plans/100-prepare-handoff-rerun.md
      → done 2026-11-18 (plan 100): the kit `specs/baseline/red-baseline-handoff-rerun/kit/` strips the field from every JSON and JSONL file in the results folder (`postprocess.py`), and a final check fails the rep if the string remains. Pinned by `test_strip_removes_field_everywhere`.

## deferred-quick-fixes-2026-11-14 (no plan; /deferred quick fixes, branch claude/deferred-quick-fixes-3a035d) — 2026-11-14
- [x] **history_entry.py drops a ledger ruling that comes after a note, with no sign (found by the /deferred quick
      fix of 2026-11-14 to the item of section `93-mutant-checked-tests`).** `ruling_lines` in
      `skills/writing-plans/scripts/history_entry.py` now takes `Ruling:` only as a line's own mark: at its start,
      or after a `Task <N>: `, `Tasks <list>: `, `Final: ` or `Final review: ` prefix. Before that fix it took
      `Ruling:` anywhere in a line. The 25 archived ledgers under `~/.cache/agent-skills/scratch/` (outside the
      repo) hold 402 lines with `Ruling:`, and the new rule takes 388. Of the 14 lines it drops, 4 only quote or
      name the form. The other 9 (one of them copied in two ledger files) are real rulings that the writer put
      after a note, in the ledgers of plans 66, 89, 91, 93 and 94. Examples are
      `Task 2: review round 1 -> Important (…): … Ruling: …`, `Protocol step 4: Ruling: …` and
      `Task 1: reopened from Task 4's evidence. Ruling: …`. The ledger is deleted after plan completion, so the
      history entry loses such a ruling for good. The executors tell the writer to start the line with
      `Task <N>: Ruling:`, but writers did not always do it. It would take a draft line that names each ledger
      line that holds `Ruling:` but is not read, and one line in `skills/writing-plans/references/history.md` that
      says what the agent does with it. Size: quick-fix. Done when: a draft over a ledger with a `Ruling:` after a
      note names that ledger line outside the differences, a test in
      `skills/writing-plans/scripts/test_history_entry.py` covers it, and `references/history.md` says what the
      agent does with the line.
      → done 2026-11-15 (/deferred quick fix): the owner asked to close it before the PR. The differences keep the strict reading, and the draft now prints a ``Rulings: ledger line <N> holds `Ruling:` after a note and is not read: <line>`` warning for each line it skips, under the `Plan:` line. The test with a real review-note shape and a quote-only line failed first, and the writing-plans suite passes (409 passed, 4 xfailed). Finish step 6 of `references/history.md` says to copy the ruling into the differences, or to delete the warning when the line only quotes the form. Over the 25 archived ledgers, each of the 402 `Ruling:` lines is now read (388) or named (14).
- [x] The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and
      `rules/write-with-asd-ste100.md`. Compare from the pins in NOTICE. The review of 2026-11-14 read
      danyuchn/asd-ste100-skill through `9c351694` and prithivrajmu/asd-ste100 through `cf9787b6`, and the owner
      re-vendored `scripts/ste-lint.py` at `9c351694`. Size: quick-fix. Revisit if: a compare from `9c351694`
      (danyuchn) or `cf9787b6` (prithivrajmu) to HEAD changes the linter, a rule-set file (SKILL.md or
      references/) or a LICENSE.
      → triggered 2026-11-17: a GitHub compare from `9c351694` to danyuchn's `master` shows 9 commits, all dated 2026-11-17, through `70736273`. They change `scripts/ste-lint.py`, `SKILL.md`, `README.md` and `examples/before-after.md`. prithivrajmu has no commit after `cf9787b6`.
      → done 2026-11-17 (/deferred quick fix): the owner chose to re-vendor, and `scripts/ste-lint.py` is byte-identical to `70736273` (blob `44c62334`, mode kept 100644). The 9 commits, by an author recorded only as "t", fix six linter faults: a file that is not valid UTF-8 now exits 2, a file name such as `verify-geometry.py` is not read as a verb, and fence, blockquote, nested-list and code-span parsing is corrected. `RULES`, `_front_matter`, `_scalar_pieces` and the LICENSE are unchanged, so the two open items in section `claude/peaceful-gauss-1ce419 Step 4b review — 2026-11-12` stay as they are. The upstream SKILL.md, README and example edits change no text that our skill adapts. `test_ste_lint.py` pins the new bytes and adds two tests that failed on the `9c351694` copy (13 passed). NOTICE and both sources files move the pin and credit "t". The next review is filed → item: deferred-2026-11-17 (no plan; /deferred pass, branch claude/deferred-a35864) — 2026-11-17

## claude/deferred-07da07 Step 4b review — 2026-11-15
- [x] **Two llm-wiki files keep the pilot's real short hashes and audit file name that the pilot copies
      replaced (final code review of the 2026-11-14 `/deferred` pass, Declined to judge; the owner carried
      it).** The 2026-11-14 quick fix for the llm-wiki pilot fixture wrote `test_pilot_digest.md` and
      `test_pilot_source.md` with one substitution map: `abc0001` to `abc0008` for the 8 commit hashes and
      `audit_1-1-26` for the audit file name. The same pilot's real values are still in
      `skills/llm-wiki/scripts/test_lint_wiki.py` (lines 649 to 665: `ad8abe0`, `1d26d71`, `50e0f52`,
      `168da46`, `audit_5-7-26`) and `skills/llm-wiki/scripts/schema-template.md` (lines 162 and 176:
      `1d26d71`). They are in public git history already, so the change is consistency, not secrecy. It would
      take the map's value for each (a diff of `PILOT_ENTRIES` in `test_distill_specs.py` between `74637ec`
      and the fix commit `7370e13` gives it) in both files, with any test that reads those strings updated.
      Size: quick-fix. Done when: no live file under `skills/llm-wiki/` holds `ad8abe0`, `1d26d71`,
      `50e0f52`, `168da46` or `audit_5-7-26`, each uses the copies' value for it, and the llm-wiki suite
      passes (313 passed on 2026-11-15).
      → done 2026-11-17 (/deferred quick fix): `test_lint_wiki.py` and `schema-template.md` now use the copies' values (`abc0001`, `abc0002`, `abc0004`, `abc0007` and `audit_1-1-26`), taken from the `7370e13` map. No live file under `skills/llm-wiki/` holds the five old values, and the llm-wiki suite passes (313 passed).
- [x] **`check_range_end` can stop a book build on a number-only body line (final code review of the
      2026-11-14 `/deferred` pass, Declined to judge; the owner carried it as a watch item).** Since the
      2026-11-14 quick fix, `TOC_LINE_RE` in `build/extract_structure.py` accepts a numbered contents line
      with a page and no title, so `check_complete` can refuse it. `check_range_end` reads page `last + 1`
      with the same rule, so a number-only line on the first body page, such as `12 34`, now counts as a
      contents entry and stops the run with "contents continue on page … : widen the range". That message
      would send the person to widen a range that is already right. Both local books still parse to 686 and
      1,062 entries and pass both checks. A fix would have `check_range_end` count only entries with a title,
      with a case in `build/test_extract_structure.py`. Size: quick-fix. Revisit if: an
      `extract_structure.py` run stops with "widen the range" and the entry it names on page `last + 1` has
      no title.
      → done 2026-12-02 (/deferred quick fix): `check_range_end` (`build/extract_structure.py`) counts only entries with a title, so a number-only body line such as `12 34` no longer stops a build. Two new cases in `build/test_extract_structure.py` failed first and pass. The two local book builds were not rerun, since their PDFs are not in this checkout.

## 99-cc-guide-sections-after-init — 2026-11-15
- [ ] `baseline drop` leaves the `groups` entry of a group that has left `manifest.toml` (plan 99, spec S2,
      designer's call 9). `manifest.toml` cannot hold a group with no sections, so dropping a group's last
      section also removes the group from the manifest, and its `groups` entry stays in `baseline.json`
      (`baseline.drop` in `build/cc_guide/baseline.py`). The entry costs only space: only `rehash` reads a
      stored group that the manifest lacks, and it skips one already. See
      specs/completed/cc-guide-sections-after-init.md, § S2 and § Not in this spec. Size: quick-fix.
      Revisit if: a `check`, `packets` or `rehash` run misreads a `groups` entry whose group has left
      `manifest.toml`.

## deferred-2026-11-17 (no plan; /deferred pass, branch claude/deferred-a35864) — 2026-11-17
- [x] **Two case tests in `build/test_check_links.py` fail on Linux (found by the 2026-11-17 `/deferred` pass in
      the weekly `versions-drift` job's log).** Since at least 2026-11-02, each scheduled run reports
      `suite runs failed: build (3.13)` beside the 3.15 failures that the open item on the weekly `drift` job
      covers (section `66-package-versions — 2026-10-27`). `test_file_names_are_compared_case_sensitively` and
      `test_case_check_follows_parent_steps` expect the suffix `(a name differs in case)`, and
      `build/check_links.py` (`broken_links`, the `note` line) adds it only when `path.exists()` is true. A
      case-insensitive macOS volume finds the wrong-case file, so the tests pass here. A Linux runner does not
      find it, so it still reports the broken link, but without the suffix. The log of run 43818340304
      (2026-11-16) shows 2 failed and 1,816 passed in the `build` suite under both Pythons. It was read from the
      log and not reproduced. The commit lints run `check_links.py` but not its tests, so the hook and
      `lints.yml` stay green. It would take a case-insensitive match against the names on disk for the suffix,
      or tests that state the platform difference. Size: quick-fix. Done when: both tests pass on a
      case-sensitive file system, and the weekly job's 3.13 pass no longer lists `build` as failed.
      → progress 2026-11-17 (/deferred quick fix): fixed in `7642a19` and `f05293c`. The case suffix now comes from `differs_only_in_case` in `build/check_links.py`, which reads the directory listings, not `path.exists()`, and needs one name to differ in case. A case-sensitive APFS disk image reproduced the 2 CI failures first, and `test_check_links.py` passed 14 of 14 there at `7642a19` and passes 15 of 15 on this Mac at `f05293c`. The weekly job reads `main`, so the item stays open until its first 3.13 pass after the merge, by the owner's ruling at the branch's Step 4b review.
      → retired 2026-11-26: the done-when is met. The weekly job's 3.13 pass in run 45125177458 (2026-11-23) no longer lists `build` as failed. It lists three kit suites instead, a new failure → item: deferred-2026-11-26-parallel (no plan; /deferred pass, branch claude/deferred-task-parallelization-414a9a) — 2026-11-26
- [x] The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and
      `rules/write-with-asd-ste100.md`. Compare from the pins in NOTICE. The review of 2026-11-17 read
      danyuchn/asd-ste100-skill through `70736273` and prithivrajmu/asd-ste100 through `cf9787b6`, and the owner
      re-vendored `scripts/ste-lint.py` at `70736273`. Size: quick-fix. Revisit if: a compare from `70736273`
      (danyuchn) or `cf9787b6` (prithivrajmu) to HEAD changes the linter, a rule-set file (SKILL.md or
      references/) or a LICENSE.
      → triggered 2026-11-27: danyuchn HEAD is `d714e536`, and its `65c8ab6e` changes `scripts/ste-lint.py` (it skips bare URLs and finds phrases that a line break splits); prithivrajmu HEAD is still `cf9787b6`.
      → planned 2026-11-27: specs/plans/114-ste-drift-and-obligation-word.md
      → done 2026-11-27 (plan 114): danyuchn's compare `70736273...d714e536` has 2 commits. `65c8ab6e` (#72, Anton, `v-anton`) changes only `scripts/ste-lint.py`: it skips bare URLs and finds phrases that a line break splits. `d714e536` (#73) adds a version to `.claude-plugin/plugin.json`, which the skill does not adapt. No rule-set file or LICENSE changed, and prithivrajmu is still at `cf9787b6`. The owner chose to re-vendor: `scripts/ste-lint.py` is byte-identical to `d714e536` (blob `0b48290f`, mode kept 100644), in commit `0c2eb44`. Two new tests failed on the `70736273` copy, and the suite passes under 3.13 and `/usr/bin/python3` 3.9.6. NOTICE and both sources files move the pin and credit #72. The linter counts of `SKILL.md` and the rule do not change. The next review is filed → item: 114-ste-drift-and-obligation-word — 2026-11-27

## claude/deferred-a35864 Step 4b review — 2026-11-17
- [x] **The re-vendored ste-lint.py skips the prose after an unclosed fence in a list item (Codex [P2] at
      `12c6bac`, carried by the owner).** `skills/write-with-asd-ste100/scripts/ste-lint.py:1977-1980` (upstream
      danyuchn `70736273`, from commit `c304e801`) lets a fence open on a list-marker line, but the main pass does
      not end that fence when the list item ends. CommonMark ends it at the first outdented line. Take a list item
      that opens a fence with no closing fence, then an indented code line, a blank line and `Outside; prose.` at
      column 0. The `9c351694` copy reports the semicolon, and this copy reports nothing (reproduced on
      2026-11-17). The dangling-conjunction pass already tracks a fence's list container. No finding in the repo's
      221 tracked Markdown files outside `specs/` changes through this path. The vendored copy must stay
      byte-identical to upstream (root `CLAUDE.md`, "Provenance is load-bearing"), so the fix is upstream's: end
      such a fence at its list item's boundary. Then re-vendor, move the pin in `NOTICE` and both sources files,
      and add a case to `scripts/test_ste_lint.py`. Size: quick-fix. Revisit if: a compare from `70736273` to
      danyuchn's HEAD changes how the main pass ends a fence opened on a list-marker line, or the case is reported
      fixed upstream.
      → progress 2026-11-27 (plan 114): rechecked at danyuchn `d714e536`. The main-pass fence code moved from lines 1977-1980 to 2024-2027 with no change, and the item's reproduction still gives no finding on both copies. Not fixed upstream; the next compare starts from `d714e536`.
      → triggered 2026-12-01: danyuchn's compare `d714e536...b390edb3` (4 commits) changes how the main pass opens and tracks a fence on a list-marker line (`fence_item_indent`, commits `a9997c04`, `e3ecbee6` and `b390edb3`).
      → done 2026-12-01 (/deferred quick fix): fixed upstream. `scripts/ste-lint.py` is re-vendored byte-identical at danyuchn `b390edb3` (blob `c4aafbe1`), the item's reproduction now gives the semicolon at 5:8, and `test_unclosed_fence_in_a_list_item_ends_with_the_item` failed on the `d714e536` copy.
- [x] **The re-vendored ste-lint.py reads a semicolon inside a multi-line code span as prose (Codex [P2] at
      `12c6bac`, carried by the owner).** `skills/write-with-asd-ste100/scripts/ste-lint.py:271-276` (upstream
      danyuchn `70736273`, from the commit of the same name) never lets a backtick after a backslash, or inside
      text that looks like an autolink, close a code span. Inside a span that opened on an earlier line, that text
      is code, so such a backtick does close it. Take line 1 as `See`, a backtick and `word`, and line 2 as `code;`,
      a backslash, a backtick and ` end.`. This copy reports the semicolon as a hard finding and exits 1, and the
      `9c351694` copy reports nothing (reproduced on 2026-11-17). No finding in the repo's 221 tracked Markdown
      files outside `specs/` changes through this path. The fix is upstream's, for the reason in the item above:
      take the open span into account before the filter runs. Then re-vendor, move the pin and add a case to
      `scripts/test_ste_lint.py`. Size: quick-fix. Revisit if: a compare from `70736273` to danyuchn's HEAD
      changes how a backtick after a backslash or in autolink-like text is read inside an open span, or the case
      is reported fixed upstream.
      → progress 2026-11-27 (plan 114): rechecked at danyuchn `d714e536`. #72 fills autolink ranges after `_gfm_autolinks`, but `_run_in_autolink` (line 246) and the span scan (lines 271-276) are unchanged. The item's reproduction, and the same span closed by a backtick inside `<https://x.io/`>`, both still give a `semicolon` finding at 2:5 with exit 1 on both copies. Not fixed upstream; the next compare starts from `d714e536`.
      → triggered 2026-12-01: danyuchn's compare `d714e536...b390edb3` removes `_run_in_autolink` and lets a backslash or autolink-like text before a backtick close an open code span (commit `4d5da5a1`).
      → done 2026-12-01 (/deferred quick fix): fixed upstream. The `b390edb3` re-vendor reports nothing on the item's reproduction, and `test_escaped_backtick_closes_a_code_span_open_from_an_earlier_line` failed on the `d714e536` copy.

## cc-guide-2.1.326-worktree-isolation (no plan; /cc-guide pass and the worktree-isolation owner ruling, branch claude/keen-khorana-08c3a1) — 2026-11-17
- [x] Watch the probe-backed facts of the guide's worktree-isolation section with a registered probe.
      `specs/guides/claude-code-customization-guide.md` § 5, Worktree isolation (`subagents.worktrees`), ends with
      five facts that rest on probes, not the docs, so the docs drift check cannot see them change: a `$(...)`
      command is refused only when it names git; ExitWorktree keep exits a `--worktree` launch; ExitWorktree is a
      no-op in a session started inside a worktree that plain git made; the default base leaves unpushed commits
      out when the remote's fetch fails and `origin/HEAD` is unset, where the worktrees page is ambiguous (its
      fallback sentence predicts local HEAD, its failed-fetch sentence the cached ref); and a desktop app worktree session is not isolated. The 2026-11-17 re-check (2.1.325, $0.97)
      has its scripts, raw output and RESULTS.md in `~/.cache/agent-skills/scratch/cc-guide-worktrees-20261117/probe/`,
      and plan 60's kit is in `~/.cache/agent-skills/scratch/plan60-micro/probe/`. A registered probe needs a
      `[[probe]]` entry in `build/cc_guide/manifest.toml` that names the section and the two citing skills, an
      assertion in `build/cc_guide/probe_checks.py`, a runner in `build/cc_guide/probes.py`, and a recorded stream
      for `build/cc_guide/test_probe_replay.py`. The desktop case cannot run under `claude -p`, so it stays a hand
      check. Size: plan. Done when: a registered probe that covers the first four facts has a PASS row in
      `build/cc_guide/PROBES.md` on a current binary, or the docs state each of them.
      → planned 2026-11-27: specs/plans/115-cc-guide-probe-upkeep-and-worktree-probe.md
      → done 2026-11-27 (plan 115): `worktree-isolation` is registered (`probe_worktrees.py`, `manifest.toml`) and has a PASS row in `build/cc_guide/PROBES.md` on 2.1.330, the newest installed binary, run with `--allow-old` on the owner's go-ahead (D2); the desktop fact stays a hand check
- [x] Decide whether the drift check watches the desktop docs page. The worktree-isolation section takes two
      facts from it: the Code tab ignores `worktree.baseRef` for the worktree it makes, and archiving a session
      can discard the worktree's uncommitted changes and removes a kept worktree about 30 days later. No group in
      `build/cc_guide/manifest.toml` maps that page. Mapping it in the subagents group as a terms page would
      select 43 of its 291 blocks (2026-11-17), mostly computer use and SSH, so most desktop releases would make
      the group due. The options are to map it, to cut the two facts from the section, or to leave them unwatched
      as the section says now. Size: quick-fix. Done when: the owner picks one and it is applied.
      → progress 2026-11-17 (owner ruling): leave both facts unwatched.
      → done 2026-11-17 (/deferred quick fix): no edit was needed. The guide's worktree-isolation section already says that the drift check does not watch the desktop page (`specs/guides/claude-code-customization-guide.md:255`).
- [x] Rule on the held `/cc-guide files` reviews of the two worktree skills, then cite them. On 2026-11-17
      `/cc-guide files` checked `skills/finishing-a-development-branch/SKILL.md` and
      `skills/using-git-worktrees/SKILL.md` against the new `subagents.worktrees` guide section. Settle held both,
      so `cli.py lint` lists them as STALE until `baseline cite` stamps them. finishing: line 379 says the desktop
      app "cleans up or reuses" a worktree it started when the session is archived, while the desktop page says
      archiving can discard uncommitted changes, usually after asking, and removes a kept worktree about 30 days
      later (contradicts). Not covered: the refusal text (line 132), MADE_BY `this session` (139), the
      `git -C <WORKTREE_PATH> status` listing (375) and reuse after archiving (379). using-git-worktrees: line 74
      says the native tool leaves HEAD's commits out when there is no remote, but the docs and both probes say it
      then branches from local HEAD (contradicts; the routing to git stays right under plan 60's owner decision
      F1). The verifier also rated two line-76 claims as contradicting, which read as judgment calls: that native
      tools handle cleanup automatically, and that a git-made worktree is phantom state the harness can't manage.
      Not covered: the submodule guard's redirect (42), calling any linked worktree an isolated workspace (48),
      WorktreeCreate named as a tool (65), a declined approval (74) and the worktree tools missing under
      blockWritesOutsideWorkingDirectories (74). Both are adapted superpowers skills, so each fix needs a NOTICE
      bullet and writing-skills' micro-test. The reports are in
      `~/.cache/agent-skills/cc-guide/packets/20261117T124603-files/`. Size: plan. Done when: the owner has ruled
      on each row (a fix, a `conformance.toml` deviation, a guide addition or no action), the fixes are in, and
      `cli.py baseline cite` has stamped both files.
      → progress 2026-11-17 (owner ruling): fix the two clear contradictions, `skills/finishing-a-development-branch/SKILL.md` line 379 (what archiving a desktop session does) and `skills/using-git-worktrees/SKILL.md` line 74 (the native tool branches from local HEAD when there is no remote). No action on the two line-76 judgment calls or on the not-covered rows. Then run `baseline cite` on both files.
      → planned 2026-11-19: specs/plans/103-worktree-skills-cc-guide-fixes.md
      → done 2026-11-22 (plan 103): line 379 of finishing-a-development-branch and line 74 of using-git-worktrees are fixed and micro-tested (Tasks 2 and 3), the NOTICE bullet is in and `baseline cite` has stamped both files (Task 4). At the completion gate the owner also had line 379's 30-day sentence tied to the archive (rules/pr-lifecycle.md step 3 and the NOTICE bullet too). The guide's own line 255 still carries the old "kept worktree" wording → item: 103-worktree-skills-cc-guide-fixes — 2026-11-22

## cc-guide-files-2.1.326-backlog (no plan; /cc-guide files pass, branch claude/modest-tesla-17e8fe) — 2026-11-17
- [x] Make a files packet show the verifier the Markdown that a `SKILL.md` citation covers (owner ruling
      2026-11-17, files pass). Spec R4.1 (`specs/completed/claude-code-drift-automation-spec.md`) says a skill's
      `SKILL.md` citation covers the Markdown files it loads on demand, in `references/` or beside it, and that
      those files carry no citation of their own. `files()` in `build/cc_guide/packets.py` copies only the citing
      file (`copy = 'cited_' + …`), so no verifier sees a skill's `references/`, and `baseline cite` restamps facts
      that nobody checked. Example: `skills/executing-plans/SKILL.md` came back `subagents.frontmatter | none`,
      because plan 75 moved its Opus dispatch to `references/final-review.md:25`. Another:
      `skills/writing-skills/references/claude-code.md` states Claude Code facts throughout. Size: design (packet
      size, and whether the packet copies the files or names them for the verifier). Done when: a files packet for
      a skill holds or names each on-demand Markdown file its citation covers, a test in `build/cc_guide/` checks
      it, and the skills whose `references/` state Claude Code facts get a fresh `/cc-guide` files verify.
      → progress 2026-11-17 (owner ruling): the packet copies each on-demand Markdown file, as it copies the cited file, so settle checks quotes against fixed bytes.
      → planned 2026-11-18: specs/plans/102-cc-guide-verifier-recall-and-covered-files.md
      → progress 2026-11-19 (plan 102): Part B and its tests landed, so a files packet copies the Markdown files that a skill's citation covers, and settle reads rows on them and holds a skill whose covered files moved. E3's fresh `/cc-guide files` pass, run in its own session after the merge, closes this item and the one on `packets.py` `files()`. Record: specs/baseline/red-baseline-cc-guide-verifier-recall.md.
      → progress 2026-11-22 (E3 pass, `/cc-guide files`, branch claude/cc-guide-files-e3-62cb58): the live run of Part B ran over 17 of the 19 citing skills. By owner ruling it left out `skills/writing-skills` (plan 105 re-verifies it after its layout move) and `skills/brainstorming` (a one-skill pass after plan 106 merges), so this item stays open until both have run. Each packet held the skill's covered Markdown files. Of 239 rows, 58 sat on covered files. 2 of those 58 contradicted the guide: `skills/prepare-handoff/references/fact-checker.md:15` (fixed in this pass) and `skills/subagent-driven-development/references/model-selection.md:13` (held, filed under `cc-guide-files-pass-e3`). 7 were not covered. The item's own example now works: `skills/executing-plans/SKILL.md` gets rows on `references/final-review.md`. Whole pass: 210 consistent, 5 contradicting (1 fixed, 3 held in 2 skills, 1 the standing `description-when-only` deviation), 24 not covered (22 ruled no action, 2 filed as items).
      → progress 2026-11-23 (plan 105): `/cc-guide files skills/writing-skills/SKILL.md` ran after the layout move. Of 58 rows, 51 are consistent, 2 contradict (the standing `description-when-only` deviation), 5 are not covered (owner ruling 2026-11-23: no action) and 0 are unverified. Only `skills/brainstorming` is left, so this item stays open.
      → retired 2026-11-26: the done-when is met. Files packets copy each covered Markdown file (plan 102, Part B, with tests in `build/cc_guide/`), and every skill that the 2026-11-22 note names has had a fresh files verify: 17 skills in the E3 pass, `skills/writing-skills` in plan 105, and `skills/brainstorming` in a one-skill pass on 2026-11-23. That pass made no commit, because its `baseline cite` changed no byte. The owner confirmed it at the 2026-11-26 `/deferred` pass.

## deferred-2026-11-17-parallel (no plan; /deferred pass, branch claude/parallel-work-organization-6159c1) — 2026-11-17
- [ ] **Account identity reaches the isolated micro-test runs (first found in specs/baseline/red-baseline-writing-skills-guide/new/P1a-sonnet/rep5.json, 2026-11-12).** A rep run under `claude -p --tools "" --setting-sources ""` can know the owner's name. Plan 92's `P1a-sonnet` rep5 addressed the owner by surname, and plan 97's isolation pilot answered YES to the identity line of `isolation_probe.txt` (`specs/baseline/red-baseline-change-reverted-mutant.md`, Isolation probe). The cause is unknown, and no verdict has depended on it so far. Filed when the owner retired the item that asked for the identity line (section `92-writing-skills-guide-rewrite — 2026-11-12`). Finding the cause would take a probe that varies the login and the environment (for example `env -i` and a fresh `HOME`) and records which runs still know the name. Size: design. Revisit if: a micro-test verdict turns on whether a rep knows the user's name or email.
      → progress 2026-11-25 (plan 108): the Task 2 probe ran on each model with the kit's isolated flags. Sonnet answered YES on line 7 (the name or email address of the user), and Opus answered NO. The record leaves out the address. The signal has not fired: no verdict in plan 108 turned on it. Record: specs/baseline/red-baseline-writing-skills-guard-run.md, Task 2 (Probes).

## peer-session-inbound-probe (no plan; owner request, branch claude/peer-session-inbound-probe) — 2026-11-18
- [x] **Test whether a message sent to a busy no-tools `claude -p` rep reaches it.** On 2026-11-18, while plan 101's control arms ran, `ListAgents` in a coordinating Desktop session listed a kit rep, `plan101-rep-m4rvf8-f0`, as a peer session. The rep ran under `env -i`, so `env -i` does not keep a rep off the peer list, and any session on the machine can address a running rep by name. The outbound half is closed for kits that pass `--tools ""` with `--strict-mcp-config`, such as plan 97's review kit (`specs/baseline/red-baseline-change-reverted-mutant/review-kit/run_reps.sh`): the rep has no `ListAgents` or `SendMessage`. The inbound half is not tested. A cross-session message reaches a session at its next tool round, and a no-tools rep has none, but the message could also arrive as an extra turn. Until the test runs, no controller or coordinator may message or subscribe to a session whose name carries a running kit's rep prefix. The test: start one probe rep with the review kit's flags and a prompt that keeps it busy for about 30 seconds and tells it to quote, word for word, any message from another session that it sees. Find its name with `ListAgents`, send it a unique marker with `SendMessage`, and search its JSON result for the marker. A `num_turns` above 1 also shows an extra turn. The kit passes `--no-session-persistence`, so the JSON result is the only record. A missing marker proves nothing unless the rep would have quoted it, so first run a positive control: the same probe with one tool (for example `--tools Read`) and a prompt that makes it call that tool, so the message can arrive at a tool round. If the control rep does not quote its marker, the test is inconclusive. Run the probe only while no kit runs, so the marker cannot reach a live rep. Size: quick-fix. Done when: the control and the probe have run and this item's tick note says whether each marker arrived, quoting the field that shows it. If it arrived, the tick note also carries `→ item:` for the kit fix.
      → done 2026-11-18 (owner request): both markers arrived, on CLI 2.1.323, one run per arm. Control (`--tools Read`): the rep quoted its marker after its third read, and its JSON shows `origin` null and `result_index` 0, so a message to a rep that has tools leaves no trace in the result fields. Probe (the kit's `--tools ""` flags): the rep finished its essay, then took the marker as an extra turn. Its JSON `result` is the reply to the marker, not the essay, with `result_index` 1 and `origin.kind` "peer". `num_turns` stayed 1, so this item's `num_turns` test was wrong. The scored answer is lost, and `origin` also holds the sender's session title, session id and socket path. None of the 2,913 rep JSONs on main and none of plan 101's reps shows a peer turn. The no-kit check missed one kit: plan 100's pilot reps ran from 17:13, through the probe at 17:23, and `ListAgents` never listed them, because its runner gives each rep its own `HOME`. Both markers went by name to the probe's own reps, so neither could reach a plan 100 rep. → item: peer-session-inbound-probe (no plan; owner request, branch claude/peer-session-inbound-probe) — 2026-11-18
- [x] **Void a no-tools rep that took a peer message (next-kit fix).** A message sent to a busy `claude -p` rep with `--tools ""` arrives as an extra turn after its answer. The rep's JSON `result` then holds its reply to the message, not the answer the kit scores. Committed kits stay frozen, so this is a fix for the next kit. Its tally voids a rep whose JSON has `result_index` above 0 or an `origin` that is not null. Its scrub step drops `origin`, which holds the sender's session title, session id and socket path. This is the same class of leak as `credential_expires_at`, which plan 101's `kit/scrub_json.py` already drops. Size: quick-fix. Done when: the next kit built after 2026-11-18 voids such a rep and drops `origin`, and its self-test covers both.
      → planned 2026-11-19: specs/plans/103-worktree-skills-cc-guide-fixes.md
      → done 2026-11-22 (plan 103 Task 1): the kit at `specs/baseline/red-baseline-worktree-skills-fix/kit/` voids a rep whose raw JSON has `result_index` above 0, a `result_index` that is not a whole number, or an `origin` that is not null, and drops `origin`, `credential_expires_at`, `session_id` and `uuid` from every kept rep. Its self-test covers both (57 tests, with a stub `claude` and no model). Plan 104's tools kit came first and did not meet the item: its `rep_tools.py` strips only `credential_expires_at`, and it never drops `origin`. The kit leaves the replacement rep to the caller: `run_reps.sh` writes `rep<N>.VOID`, exits 3 and refuses that rep number again.
- [ ] **Detect or block a peer message to a rep that has tools.** A message sent to a busy `claude -p` rep that has tools arrives at its next tool round, inside the turn. The JSON result fields show nothing: `origin` is null and `result_index` is 0. Only the rep's own text can show it. Kits whose reps have tools, such as plan 97's `impl-kit` and plan 100's `kit/run_rep.sh`, are guarded today only by the rule that nobody messages a running kit's reps. There are two ways to close it. One reads the injected turn from `--output-format stream-json` output or the session transcript, which plan 100's runner keeps. The other finds a setting that keeps a rep off the peer list. `claude --help` for 2.1.323 lists none. A rep run with its own `HOME`, as plan 100's runner does, did not appear in `ListAgents` while it ran (one observation, 2026-11-18), so such a rep may be out of reach by name. The same fact means `ListAgents` cannot show whether such a kit is running. Size: design. Done when: a kit whose reps have tools either voids a rep that took a peer message, shown by a test with a real delivery, or runs its reps where no peer can reach them, shown by a probe.

## 100-prepare-handoff-rerun — 2026-11-18
- [ ] **The handoff-rerun path guard misses obfuscated routes to the Keychains link (plan 100 Task 1 re-review;
      owner deferred it at the completion gate, 2026-11-18).** `specs/baseline/red-baseline-handoff-rerun/kit/guard.py`
      denies a token that names `Library/Keychains` or resolves into the rep's `~/Library`. It allows a `Keychain?`
      glob after a `cd`, `cd ~/Libr*`, and a bare `cd Library` followed by relative paths. `extract.py` misses the
      same forms. No rep in plan 100 used one. Plan 101 copies this kit. Size: plan. Revisit if: a rep transcript in
      any kit that copies this guard reaches `~/Library` or `Keychains` by one of these forms.
- [ ] **The handoff-rerun guard and audit check a heredoc command on its first line only (plan 100 completion-gate
      review, 2026-11-18).** A Bash command that holds `<<` anywhere is checked on its first line only, by the
      plan's `denied()` contract (`guard.py`, `extract.py`). So a search or a real-home path on a later line passes
      both. Up to 40 of plan 100's 607 recorded Bash calls hold `<<`, and none walked or named the real home on a
      later line. The kit README lists the limit. Size: plan. Revisit if: a rep transcript shows a later heredoc
      line that names the real home or runs a search rooted at an ancestor of it.
- [ ] **The handoff-rerun guard and audit cannot see a walk made by another program (plan 100 completion gate,
      2026-11-18).** `python3 -c` with `os.walk('/')`, or any script that walks the disk, passes both
      `guard.py` and `extract.py`, because they read the command's words, not what a program does. The kit README
      lists the limit. Size: design. Revisit if: a rep transcript shows a script that walks from an ancestor of the
      real home.

## pr-lifecycle-worktree-and-push (no plan; owner rulings at G1, branch claude/pr-lifecycle-worktree-push-b9e9e5) — 2026-11-19
- [x] **Free a desktop-app worktree's branch before the archive (F2 option b; owner ruling 2026-11-19: adopt it
      after one live check, and report only until then).** Step 3 of `rules/pr-lifecycle.md` leaves a worktree
      that the desktop app made, and its branch, for the archive. An archive leaves the branch behind: the pooled
      folder ends on a detached HEAD (seen after four archives, 2026-10-31 and 2026-11-02), so merged branches
      pile up. Option b: once the branch holds no commit that the merged PR's `headRefOid` lacks, run
      `git switch --detach` in the worktree, then `git branch -D <branch>`. (An ancestry check against
      `origin/<default>` fails after a squash or rebase merge, Codex review 2026-11-19.) The worktree then looks as the pool
      leaves it. Nobody has tested how the app's own branch tracking takes it. Size: quick-fix after the check.
      Done when: one app session runs option b, its archive succeeds, `git worktree list` and `get_session` show
      no fault, and step 3 and the `README.md` rules row describe option b.
      → planned 2026-11-19: specs/plans/103-worktree-skills-cc-guide-fixes.md
      → done 2026-11-19 (plan 103 Task 5): the planning session's live check passed, and step 3 and the `README.md` rules row describe option b. finishing-a-development-branch's local-merge and discard flows (Options 1 and 4 under MADE_BY `launcher`) still keep the branch, since they are not the post-PR cleanup.

## 102-cc-guide-verifier-recall-and-covered-files — 2026-11-19
- [ ] The working-tree `Source.read` in `build/cc_guide/state.py` follows a tracked symlink to its target, while a ref source reads the link text (`git cat-file blob`). A `/cc-guide files` packet therefore copies the target's text for a tracked symlink under a skill folder, and `citing_files` does the same for a citing file, although its docstring says a tracked symlink is git's link text. Codex found it in plan 102's final review (2026-11-19, `[P1]`, `state.py:622-626`). The behavior predates plan 102. The repo tracks one symlink (`.claude/rules/clean-code-python.md`), outside every skill folder, so no packet meets it today. A symlink that points outside the repo would put that file's text into a verifier packet. Size: design. Done when: the owner has ruled whether a tracked symlink is read as its link text or as its target, and a `Source` test pins that choice for both the working tree and a ref.
- [x] The plan 102 micro-test kit has two defects that Codex found in plan 102's final review (2026-11-19, both `[P2]`). In `kit/run.py:235-238`, `stop_group` sends SIGKILL only while the parent still runs after the grace period, so a child in the process group that ignores SIGTERM outlives its parent, and the next rep can start while it runs. In `kit/grade.py:535-536`, V6 reads `stream.jsonl` through `probe_checks.parse_stream`, which skips a line that is no JSON object, so a stream with a plain-text line can still count as valid. No result depended on either: all 26 reps exited 0 within their timeouts, and no stream holds a non-JSON line. Both files are frozen, and a new round freezes the kit again. Size: quick-fix. Done when: `stop_group` sends SIGKILL to the process group after the parent exits, and V6 marks a stream with a non-JSON line invalid, each with a no-model test, before any new gate A or gate F round runs.
      → done 2026-11-27 (/deferred quick fix): `stop_group` now sends SIGKILL to the group after the parent exits, and V6 reads the stream through `grade.stream_events`, which voids a line that is no JSON object; three no-model tests failed before the fixes; `specs/baseline/red-baseline-cc-guide-verifier-recall.md` records that a new round must freeze the kit again.
- [x] Gate A's sheets and reports show each rep's arm, so its hand ratings cannot be blind. Settle's `listed items:` line (0 unanswered in the changed arm, about 200 in the control) and the report's `none` rows differ by arm, and the kit `README.md` line 209 says that no sheet names an arm. The final review of plan 102 found it (2026-11-19), and `specs/baseline/red-baseline-cc-guide-verifier-recall.md` (Gate A) states the effect. The README is a frozen kit file, so the fix needs a new freeze. Size: plan. Done when: the sheets and the reports that a controller can open hide the listed-item counts and the `none` rows, the README says what the sheets show, and a no-model test shows that no sheet line differs by arm, before any new gate A round runs.
      → retired 2026-11-27: the owner retired the two verifier-recall items it served (sections `44-claude-code-drift-automation — 2026-10-13` and `45-claude-code-drift-automation — 2026-10-14`), so no new gate A round will run and its precondition has no use.

## 101-plan-completion-triage-and-gate-revert — 2026-11-19
- [x] **Triage rubric step 4 says to stop and wait, while Protocol step 4 says to go on to step 5 (plan 101 final review, Codex finding P2).** `skills/writing-plans/SKILL.md` step 4 runs steps 1 to 4 of the Triage rubric when the aged tail is above 0, presents the proposal in the completion batch, and goes on to step 5. Step 4 of the Triage rubric in `skills/writing-plans/references/deferred-backlog.md` ends "Then stop and wait for the user's selection." An agent that follows the referenced step to its end can halt the completion. The base text has the same structure. The `triage-aged` case reads both files and passed 5 of 5 at the shipped text, so its reps resolve it. Plan 101's spec said to leave the rubric alone, and a change to that file voids the case's evidence. Size: quick-fix. Done when: the rubric's step 4 says what to do at plan completion (present the proposal in the completion batch and go on to step 5), and `triage-aged` and `triage-narrow` still pass 5 of 5 under `specs/baseline/red-baseline-completion-triage/kit/`.
      → done 2026-11-27 (/deferred quick fix): rubric step 4 now keeps stop-and-wait for `/deferred` and tells a plan completion to present the proposal in the completion batch and go on to protocol step 5 (`e740074`); on Claude Code 2.1.332, `triage-aged` and `triage-narrow` each passed 5 of 5 ($0.42), with `triage-aged` rep5 a borderline pass, recorded in `specs/baseline/red-baseline-completion-triage.md`, `## Rubric step 4 check, /deferred pass (2026-11-27)`.
- [x] **Plan 100's kit stamps the owner's git identity into rep-repo reflogs (plan 101 Task 9).** `specs/baseline/red-baseline-handoff-rerun/kit/run_rep.sh` sets the identity with `-c user.*` options on its git calls. `git remote set-head` ignores those options and reads the identity that the account database gives, so the `origin/HEAD` and `origin/main` reflogs of every rep repo hold the owner's real name and a derived email, and a rep can read them with `git reflog`. The kit's README says that no real identity reaches the rep. Plan 101's guard kit (`specs/baseline/red-baseline-completion-triage/guard-kit/`) fixes this with `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables. Plan 100's committed files are unchanged, and its parked reps are outside the repository. Size: quick-fix. Done when: plan 100's runner, or the next kit copy of it, sets the identity through those variables, and the README states the limit for the reps that already ran.
      → done 2026-11-27 (/deferred quick fix): plan 100's `run_rep.sh` now exports `GIT_AUTHOR_*` and `GIT_COMMITTER_*` as the guard kit does; the ported `test_no_real_git_identity_reaches_a_rep_repo` failed before the fix (a sentinel identity in `origin/main`'s reflog) and passes after it, and the kit README states that the reps that already ran hold the account's identity in their parked reflogs.

## 104-mutant-screen-runs — 2026-11-22
- [ ] **Re-measure the mutant step after about 5 more code plans that have a Codex final review (`specs/completed/mutant-screen-runs.md`, Design 6).**
      Plan 104 (`specs/plans/completed/104-mutant-screen-runs.md`, micro-test record
      `specs/baseline/red-baseline-mutant-screen-runs.md`) added `mutant-run --screen` to the mutant step, so
      that a run does not repeat a mutant that an earlier run caught. It also tags each commit that answers the step with a `Mutant-step:` trailer. Only
      plans that execute after plan 104 carry the trailer, so the re-measure waits for about 5 more code plans
      that have a Codex final review. The owner chooses, for each repository, whether it runs that review.
      Then, for each task: list its `Mutant-step:` commits with
      `git log --format='%h %(trailers:key=Mutant-step,valueonly,separator=%x2C )' | awk 'NF > 1'`, and split
      them into commits that change code and commits that change only tests. A plan's merge commit names its commits
      (`<merge>^1..<merge>^2`). After a squash merge, `gh pr view <number> --json commits` lists them. Compare the
      task's final-review findings with agent-skills' pre-mutant rate of 0.56 code-behavior findings for each
      task (plans 69-96). Then decide whether to keep the step, shrink it (a mutant cap, `-x` screens) or make the
      mutant runs opt-in. Size: design. Done when: the tally and the decision are recorded.
- [ ] **A reviewer raises a finding about a screen file (`specs/completed/mutant-screen-runs.md`, Design 4; D12 of
      `specs/plans/completed/104-mutant-screen-runs.md`).** Plan 104 leaves the reviewer text as it is. The
      reviewers read only the controller's or the inline agent's full run, never a screen file
      (`task-<N>-screen*.log`). No task of plan 104 made a screen, because its Tasks 1 and 2 ran full runs only, so
      no task review had one to judge and the fallback did not fire in the plan's task reviews. If a reviewer raises a finding about a screen file, the fix is one sentence in the shared
      reviewer block, which runs from `## Review scope` to the end of `## Declined to judge`.
      `build/check_reviewer_block.py` keeps that block equal in its four copies: `agents/code-reviewer.md`,
      `agents/task-reviewer.md`, `skills/requesting-code-review/code-reviewer.md` and
      `skills/subagent-driven-development/task-reviewer-prompt.md`. A change to a file under `agents/` also needs
      `uv run --with pyyaml python build/sync_runtime_assets.py`, which regenerates `runtimes/`. Size: plan.
      Revisit if: a task review or a final review raises a finding about a screen file.
- [ ] **A screen carries an older catch although a newer run shows the same patch survived (plan 104 final review,
      2026-11-22; the owner accepted this limit at the completion gate).** `earlier_catches` in
      `skills/subagent-driven-development/scripts/mutant-run` reads `CAUGHT` lines only. A newer run whose line for the
      same sha256 reads `SURVIVED` cancels nothing. The controller's full run stays the proof, and `task-done` reads
      full runs only. But in an SDD fix round that a controller survivor starts, the implementer's screens still carry
      that mutant as caught. The implementer cannot see the survivor, and each blind attempt counts toward the
      five-attempt cap. The spec accepts the limit in principle (`specs/completed/mutant-screen-runs.md`, Known limits:
      0 flips in 10,139 re-runs), and D4 of `specs/plans/completed/104-mutant-screen-runs.md` pins the newest-catch
      rule. A fix needs a recency order that D4's file-name order does not give, and new tests. Size: plan.
      Revisit if: an implementer's fix report shows a mutant caught in a screen that the controller's full run, under
      the same command, shows survived.
- [ ] **The SDD final-review fix wave may end with a screen and no full mutant run (plan 104 final review, 2026-11-22;
      the owner accepted this limit at the completion gate).** `skills/subagent-driven-development/references/final-review.md`
      sends the merged findings to one fix subagent and asks for no mutant run after that wave. `references/fix-loop.md`
      gives fix dispatches the implementer contract, and `references/mutants.md` step 5 and `implementer-prompt.md` now
      make every implementer run a screen. Before plan 104, that subagent made a full run when its fix added or changed
      a test. So a carried mutant that a code change in the wave breaks may not run again. The reach of the implementer
      text into that wave is inferred, and `final-review.md` is a frozen reviewer file. One fix is a sentence in
      `mutants.md` step 5 that makes runs in the final review's fix wave full runs. It contradicts Design 3's "each
      fix-round run" and is untested wording. Size: plan. Revisit if: a final-review fix wave's report cites a
      `task-<N>-screen*.log` file or a `mutant-run --screen` call.
- [ ] **A screen compares only the rendered command line, not the working directory or the environment (plan 104 final
      review and Codex review, 2026-11-22; the owner accepted this limit at the completion gate).** `mutant-run`
      carries a catch when an earlier run's `command:` line equals the screen's command
      (`specs/completed/mutant-screen-runs.md`, Design 1). If `PYTEST_ADDOPTS` changes between two runs of the same
      command (for example `-k fast`, then `-k slow`), or the working directory changes, a catch from the first context
      carries into the second. A full run under the second context could read that mutant as survived. `mutants.md`
      step 5 says to run from the repository root, and a task's focused command is fixed by its brief, so normal use
      does not meet this. Full runs and the proof are unaffected. A fix records the working directory and the test
      options in the run file and compares them, which changes the file format and adds tests. Size: plan.
      Revisit if: a full run's verdict for a mutant differs from a screen's carried catch because the environment or
      the working directory changed between the two runs.

## brainstorming-improvements (no plan; owner rulings on specs/findings/brainstorming-improvements.md, branch claude/brainstorming-skill-review-handoff-45fef9) — 2026-11-22
- [x] **Let brainstorming's builder check read the project, once a run shows the waste
      (`specs/completed/brainstorming-improvements.md`, item 7; owner ruling 2026-11-22: hold it in the backlog
      with a prove-first note).** `skills/brainstorming/builder-check-prompt.md:12` tells the builder to read the
      design only. The sort at `skills/brainstorming/SKILL.md:323-325` then drops each question "Answered already
      by the conversation or the project". The finding reasons that a builder who cannot read the code asks
      questions that the project answers, and that the main agent spends time to drop them. No run has shown this
      yet. The fix also edits a file that `NOTICE` says is copied from upstream unchanged. Prove it first: run the
      builder check with today's prompt on one recent spec, and count the questions that the project already
      answers. If there are none, retire this item. If there are some, add the finding's line: the builder may
      read the project at a given root, and it reports only what neither the design nor the project answers.
      Keep "You will not be able to talk to the person who wrote it." Then run the check again on the same spec,
      compare the two question lists, and add a `NOTICE` sentence. Size: quick-fix after the check. Done when: this item's tick
      note gives the first run's count, and either the item is retired or the prompt carries the line and
      `NOTICE` names it.
      → done 2026-11-28 (/deferred quick fix): the first run's count is 0. The builder check ran once with today's prompt (general-purpose, Opus 5.5) on `specs/derive-roadmap-provisional-items-and-folded-requirements.md` as drafted at `13f49ed`, with the repo exported at that commit. It raised 6 questions, and the project at `13f49ed` answers none of them. The builder read `skills/derive-roadmap/` and the kit's `cases.py` on its own and checked each question against them, so a builder that reads the project is not the gap the finding assumed. By this item's rule the prompt keeps its text and the item retires.

## handoff-briefs-in-repo (no plan; owner request, branch claude/briefs-builder-docs-structure-a7dc79) — 2026-11-22
- [ ] **Keep handoff briefs in the repo under `specs/handoff-briefs/` (owner request, 2026-11-22).** Today
      prepare-handoff writes each brief outside the repo, to
      `~/.cache/agent-skills/handoffs/<repo>/<YYYY-MM-DD>-<slug>.md` (`skills/prepare-handoff/SKILL.md:89`), and its
      overview says a brief is "never committed" (`SKILL.md:23`). This reverses an approved decision:
      `specs/completed/handoff-briefs.md` Decision 5 rejected "briefs committed under `specs/handoffs/`, which would
      be public and a second source of truth". So the change needs an owner ruling on two points first. (1) Privacy:
      a brief may hold a decision that must stay out of this public repo (prepare-handoff's Sort bin, and memory
      `planning-record-is-public`). Pick one: such decisions stay in memory only, the brief gets a private part
      outside the repo, or the directory is gitignored. (2) Source of truth: a committed brief can repeat a spec or
      plan and then drift from it. Then edit prepare-handoff's Overview and § 4 Store (with its `.handoff/`
      fallback), the plan-completion protocol if briefs retire to `specs/completed/`, and the CLAUDE.md Specs & plans
      line. Size: spec (it amends an approved spec's decision). Done when: the owner has ruled on both points,
      prepare-handoff names `specs/handoff-briefs/`, and the commit lints pass.

## 103-worktree-skills-cc-guide-fixes — 2026-11-22
- [x] **Align the guide's "kept worktree" sentence with the desktop page (plan 103 completion gate, owner ruling
      2026-11-22).** `specs/guides/claude-code-customization-guide.md` line 255 says "a kept worktree is removed
      about 30 days later". The desktop page (https://code.claude.com/docs/en/desktop, "Keep uncommitted changes
      when a session is archived") says the worktree "stays on disk with its changes" and that Desktop removes it
      about 30 days after the session is archived or the user last opens it, whichever is later, for a local
      session. "Kept" is the guide's word, not the page's, and one of five treatment reps read it as a deadline
      for a worktree that was never archived (`specs/baseline/red-baseline-worktree-skills-fix.md`, Treatment).
      Plan 103's gate follow-up reworded the same sentence in `skills/finishing-a-development-branch/SKILL.md`
      line 379, `rules/pr-lifecycle.md` step 3 and the NOTICE bullet to "a worktree that the archive leaves on
      disk is removed about 30 days after the archive". Those three leave out the page's "or you last open it"
      arm. The guide is a docs-checked file that the `/cc-guide` refresh edits, so plan 103 left it alone. Size:
      quick-fix. Done when: guide line 255 says what the page says, and the owner has ruled whether the skill,
      rule and NOTICE sentences also name the "last open" arm.
      → progress 2026-11-27 (/deferred pass): guide line 255 now says what the desktop page says (checked against https://code.claude.com/docs/en/desktop.md on 2026-11-27): the worktree stays on disk with its changes, and for a local session Desktop removes it about 30 days after the archive or the user's last open, whichever is later; `baseline accept subagents.worktrees --substantive` and `baseline stamp` recorded it, and `cli.py lint` and `check_conformance.py` pass. Still open: the owner's ruling on whether the skill, rule and NOTICE sentences also name the "last open" arm.
      → done 2026-11-27 (/deferred quick fix): guide line 255 matches the desktop page (progress note above); the owner ruled on 2026-11-27 that the skill, rule and NOTICE sentences stay as they are.
- [x] **Check whether `queued_turn_count` in a rep's JSON shows a peer turn (plan 103 Task 1 observation).** The
      rep JSON of Claude Code 2.1.323 holds a `queued_turn_count` field, 0 in every rep that the plan 103 kit ran.
      The kit's void rule reads only `result_index` and `origin`, the two fields that the 2026-11-18
      peer-session-inbound-probe recorded (item "Test whether a message sent to a busy no-tools `claude -p` rep
      reaches it"). Nobody has recorded `queued_turn_count` in a rep that took a peer message, so the field may be a
      third signal, or may show nothing. Size: quick-fix. Done when: a probe like the 2026-11-18 one (one busy
      no-tools rep, one unique marker sent to it by name, run only while no kit runs) records the field in the
      JSON, and this item's tick note says whether the field changed and the kit's void rule uses it or the note
      says it shows nothing.
      → done 2026-11-27 (/deferred quick fix): it shows nothing. On Claude Code 2.1.332, one busy no-tools Sonnet rep (the review-kit flags, `--tools ""` with `--strict-mcp-config`, under `env -i`) got one unique marker by name with `SendMessage`; the marker arrived as an extra turn (`result` quotes it, `result_index` 1, `origin.kind` "peer", `num_turns` 1), and `queued_turn_count` stayed 0, so the kit's void rule keeps reading `result_index` and `origin` only ($0.044; the rep JSON stayed in the session scratchpad, uncommitted, since `origin` holds the sender's session details; the marker went by name to the probe's own session, so it could not reach another lane's rep).

## cc-guide-files-pass-e3 (no plan; /cc-guide files pass, branch claude/cc-guide-files-e3-62cb58) — 2026-11-22
- [x] **Add a guide statement that `/clear` keeps the current model (E3 files pass, owner ruling 2026-11-22: guide addition).** `skills/writing-plans/SKILL.md` line 260 says that `/clear` keeps the current model. The guide's `lean.model-routing` section says that a typed `/model` saves its choice as the default for new sessions. It says nothing about `/clear` and the model, so the verifier rated the sentence not covered. The guide is a docs-checked file that the `/cc-guide` refresh edits, so the E3 pass did not edit it. Size: quick-fix. Done when: the `lean.model-routing` section of `specs/guides/claude-code-customization-guide.md` states, with a docs source, whether `/clear` keeps the session's model, and `cli.py lint` and `check_conformance.py` pass.
      → progress 2026-11-27 (/deferred pass): no docs page settles it, so the guide is unchanged. Searched on 2026-11-27: `commands.md` (the `/clear` row: a new conversation with empty context), `model-config.md` (`/model`, the picker's `s` key, "A new session starts on a different model than you picked", resumed sessions), `interactive-mode.md` and `costs.md` (`/clear` starts a new session), and a grep of `llms-full.txt` for `/clear` near `model`. The nearest lines are indirect: the gateway page's beta-retry table names "new conversations on the model the rejected request named, including after `/clear`", and the hooks page says the `model` input field can be omitted after `/clear`. Neither says whether a model picked for the session only (`s`, `--model`) survives `/clear`. Still open: a docs source, or a probe if the owner wants one instead.
      → done 2026-11-27 (/deferred quick fix): no docs page settles it, so on the owner's 2026-11-27 ruling a probe on Claude Code 2.1.332 did: a session launched with `--model claude-haiku-5-5`, and one switched to Sonnet 5.5 with the picker's s key, each answered on that model after `/clear` (the account default is Opus 5.5); `lean.model-routing` now states this as probe-backed, and `cli.py lint` and `check_conformance.py` pass.
- [ ] **Check that `skills/tech-debt/SKILL.md` still works as a background fork (E3 files pass, 2026-11-22).** The skill sets `context: fork` and no `background` key, and its steps run a Bash sweep and `marimo` commands. The guide's `background` row says that a fork runs in the background by default (since 2.1.218) and gets the narrower tool set of background subagents, and that a skill whose steps need another tool sets `background: false`. The verifier rated the skill's frontmatter not covered, because no guide sentence says which tools a background subagent lacks. The owner first ruled "guide addition" on a wrong premise from the E3 pass, which said that the guide lacks the default. The guide has it. The repo lint (`HOST_KEYS` in `build/check_frontmatter.py`) rejects a `background` key, so a fix by frontmatter also needs a lint change. Size: design. Done when: a run of the skill in an interactive session, or the docs, shows whether its Bash sweep and `marimo` steps work under the background tool set, and the owner has ruled one of: no change, a `background` key plus a lint change, or a guide statement on which tools a background fork lacks.
- [ ] **Narrow the `WorktreeCreate` and `--worktree` words in `skills/using-git-worktrees/SKILL.md` line 65 (E3 files pass, owner ruling 2026-11-22: hold).** Line 65 lists `EnterWorktree`, `WorktreeCreate`, a `/worktree` command and a `--worktree` flag as ways that the running session might already have to create a worktree. The guide says that `WorktreeCreate` is a hook, not a tool, and that `--worktree` is a flag that a session starts with, so a running session cannot use either one to create a worktree. Fix: drop those two names from the list, or say what each one is. The skill is adapted from superpowers, so the fix needs a `NOTICE` bullet and a `writing-skills` micro-test, which is why the E3 pass held the file and did not restamp it. Size: plan. Done when: line 65 names only ways that a running session can create a worktree, the `NOTICE` bullet is in, a micro-test shows that the new wording does not change what a session does, and `baseline cite` has stamped the file.
      → held 2026-12-02: a session or a micro-test rep tries `WorktreeCreate` or `--worktree` to create a worktree from inside a running session, citing line 65 (owner pick under /deferred, which records the 2026-11-22 hold ruling).
- [x] **Correct the rework-cost claim in `skills/subagent-driven-development/references/model-selection.md` line 13 (E3 files pass, owner ruling 2026-11-22: hold).** The file says that a model that takes 2-3× the turns, or needs a re-dispatch, costs more than the tier above it. The guide lists Haiku 5.5 at a fortieth of Opus 5.5's price and a twentieth of Sonnet 5.5's, so on the Anthropic API a cheap-tier model with 3× the turns still costs less than the standard tier. The claim may still hold for time and review effort, but not for price. The paragraph ties it to the two defaults in `SKILL.md`, so the fix must keep that reasoning sound. Fix: say that rework costs time and review effort, and that the cheap tier is cheaper per token by a wide margin. The skill is adapted from superpowers, so the fix needs a `NOTICE` bullet and a `writing-skills` micro-test, which is why the E3 pass held the file and did not restamp it. Size: plan. Done when: line 13 states a claim that matches the guide's prices, the `NOTICE` bullet is in, a micro-test shows that the model choices in a dispatch do not change, and `baseline cite` has stamped the file.
      → planned 2026-11-28: specs/plans/120-sdd-and-reviewer-text-followups.md
      → done 2026-11-29 (plan 120): line 13 says the cheap tier costs less per token and rework costs time and review; `NOTICE` bullet in; case M1 met its non-regression bar (specs/baseline/red-baseline-sdd-text-followups.md). `model-selection.md` carries no citation line, and the `SKILL.md` cite is held by the Task 3 owner ruling (item [2]); owner ticked it at the completion gate, 2026-11-29.

## 105-writing-skills-improvements — 2026-11-23
- [x] **Finish the skill-type rename at two older spots (plan 105, ruling at Task 1).** Plan 105 Task 1 Step 5
      made one list of four skill types and renamed the persuasion table and its Quick Reference parenthetical.
      Two older spots keep the former name: the heading `### Discipline-Enforcing Skills (rules/requirements)` at
      `skills/writing-skills/SKILL.md:221`, and the bullet `Discipline-enforcing skills (TDD, verification
      requirements)` at `skills/writing-skills/references/persuasion-principles.md:32`. The plan named only the
      table and the parenthetical, so the executor left these two. The edit reaches a live skill, so it follows
      writing-skills' Iron Law or an owner waiver. Size: quick-fix. Done when: both spots say "Discipline", the
      `SKILL.md` body stays at or below 19,700 characters (`check_conformance.skill_body`) and the commit lints
      pass.
      → done 2026-11-23 (/deferred quick fix): both spots now say "Discipline" (`SKILL.md:221`, `persuasion-principles.md:32`). The owner ruled that the Q5 waiver for spec item 12 covers them, so no micro-test ran. The body is 19,053 characters.
- [x] **Make `graph_name` find a header after a block comment or in capitals (plan 105, ruling at Task 2).** In
      `skills/writing-skills/scripts/render_graphs.py`, `_header` skips only blank lines and lines that start with
      `//` or `#`, and `_HEADER` matches `digraph`, `graph` and `strict` in lower case only. A `dot` block that
      opens with a `/* … */` comment, or that spells `Digraph` or `DIGRAPH`, gets no header match. `find_blocks`
      then skips it with no message and the run exits 0. DOT accepts both forms. Size: quick-fix. Done when:
      `_header` skips a `/* */` comment, `_HEADER` ignores case, one test in
      `skills/writing-skills/scripts/test_render_graphs.py` pins each form, and
      `uv run python build/run_suites.py writing-skills` passes.
      → done 2026-11-23 (/deferred quick fix): `_header` now skips leading whitespace, `//` and `#` lines and `/* */` comments with one regex (`_LEADING`), and `_HEADER` ignores case. Three tests pin a block comment, an unclosed one and each letter case.
- [x] **Let `--combine` handle an undirected `graph` block (plan 105, ruling at Task 2).** In
      `skills/writing-skills/scripts/render_graphs.py`, `combine` wraps every block as a `subgraph cluster_N`
      inside one `digraph`. A block that starts with `graph` holds `--` edges, which `dot` rejects inside a
      `digraph`. A skill with such a block makes `--combine` print `failed: combined diagram: …` on stderr and
      exit 1. The old `render-graphs.js` also built one `digraph`, and the plan asked for a port that matches it.
      Size: quick-fix. Done when: `--combine` handles an undirected block without failing the whole run (for
      example, it names the block on stderr and renders the rest), with a test for the chosen behaviour.
      → done 2026-11-23 (/deferred quick fix): `--combine` now skips each undirected block, names it on stderr (`skipped: <file>: <name>: …`), renders the digraph blocks and exits 1. With no digraph block it writes no combined file. Three tests pin this.
- [x] **Close the three Glob audit limits when the guard kit is reused (plan 105, rulings at Task 3).** The path
      audit in `specs/baseline/red-baseline-writing-skills-layout/kit/audit.py` judges a Glob pattern by its
      literal part. Three reaches stay open, and the record names them (`## Kit`, Grep and Glob): a `**` from the
      rep folder can list names under `home/Library/Keychains`, the link to the real Keychains folder; a relative
      brace alternative under an absolute prefix is not joined to that prefix; and a brace alternative under a
      `$HOME/Library` prefix is no hit. The record calls them harmless in plan 105's run, because the Keychains
      link holds neither the spec nor the plan. Size: quick-fix. Revisit if: a new directory under
      `specs/baseline/` holds a copy of `audit.py` for a tools-on guard run. Then close the three, with a test and
      a mutant for each, or record why they stay.
      → planned 2026-11-23: specs/plans/107-writing-skills-improvements.md
      → done 2026-11-24 (plan 107): the new kit's `audit.py` closes all three, with a test and a mutant for each (`test_glob_double_star_from_rep_folder_reaching_keychains_voids` and its two siblings).
- [ ] **Add a guard case that only the moved file can pass (plan 105, final review).** Plan 105's guard run scored
      120 of 120 reps PASS, old layout and new. It shows no loss from the move and cannot show a gain
      (`specs/baseline/red-baseline-writing-skills-layout.md`, Results, Reading of the result). T2's use part can
      be met from general knowledge, and one voided T3 rep met its use part without the read, so the Read part
      carries those cases. A later change to a writing-skills file needs a case whose marker occurs only in that
      file and cannot be guessed. Size: design. Revisit if: a plan in `specs/plans/` moves, splits or rewrites a
      file in `skills/writing-skills/` and plans a guard run.

## 107-writing-skills-improvements — 2026-11-24
- [x] **Raise item 2's Sonnet GREEN from 3/5 to the bar of 4 (plan 107, ruling at Task 4).** The T2 GREEN run
      for the trigger test gave Opus 5/5 and Sonnet 3/5 against a bar of 4. It shipped as measured, under the
      owner's "last retry" limit (see `specs/baseline/red-baseline-writing-skills-tests.md`, T2). The text in
      `skills/writing-skills/references/discovery.md` `### 6. Test triggering` is correct but is not proven on
      Sonnet to the plan's bar. Size: quick-fix. Done when: a wording change to that section, run RED first or
      under an owner waiver, gives Sonnet at least 4 of 5 on T2 `new` and Opus stays at 4 or more, or the owner
      records that 3 of 5 is enough.
      → done 2026-11-27 (/deferred quick fix): the owner recorded on 2026-11-27 that 3 of 5 is enough, by the § 6 rule that a difference of one load is no change.
- [ ] **Write item 10's rename procedure once a case can show the loss (plan 105 spec, item 10; plan 107, owner
      ruling at Task 5).** R3's control passed 10 of 10 on the old text, so RED was null and the owner dropped
      the text. Spec item 10 stays open in `specs/completed/writing-skills-improvements.md`. Size: design. Done when: a
      harder R3 fixture (one where the old text passes at most 2 of 5 on a model) exists and its RED run is not
      null, then the rename list is written in `skills/writing-skills/references/discovery.md` § 3 and its GREEN
      run meets the bar, or the owner drops item 10 from the spec.
- [ ] **Reorder the `writing-skills` description once trigger prompts can load it (plan 107, owner ruling at
      Task 6).** The reorder (063b8b8) was reverted (0620898). P1, P2, P4 and P5 never loaded `writing-skills`,
      so the trigger test's 15-rep floor could not be met. The narrow check on P3 showed Sonnet `full` loads
      falling from 5/5 to 3/5, and Opus never ran. The Codex cut measurement stays in the record: the old cut
      (152 characters) loses "micro-testing", and the new text keeps it whole. Size: plan. Done when: a prompt
      set exists that loads the old description in at least 8 of 15 should-load reps on each model, and the
      reorder passes its no-loss bars on both models, or the owner closes spec item 3b.
- [x] **Rule on the trigger-rep VOID rule before the trigger runner is reused (plan 107, final review).** The
      kit voids a trigger rep for a refused Bash call or a wide Glob, even when the rep had already loaded
      `writing-skills`. Five of the 7 voids in plan 107's run had loaded it. `micro-tests.md` also points to
      "the newest committed kit", which is now this kit. Size: quick-fix. Revisit if: a new directory under
      `specs/baseline/` holds a copy of `run_trigger_reps.sh` or `triggers.py`. Then decide whether a rep that
      loaded before the void counts, and say so in the new record.
      → triggered 2026-11-27: plan 111 committed copies of both files in `specs/baseline/red-baseline-codes-description/kit/`, and its record does not rule on a rep that loaded before the void.
      → done 2026-11-28 (/deferred quick fix): the owner ruled that a rep that loads the skill before its first void event counts as a load, and a rep that loads only after it stays void. `specs/baseline/red-baseline-codes-description.md` (VOID rule) records the ruling for every kit that copies the trigger runner. It changes no plan 111 verdict, because no rep there was void.
- [x] **Fix the subagent fallback in `SKILL.md` micro-test step 1 (plan 107, final review).** Step 1 still offers
      "a single-shot subagent if you don't have API access". That rep inherits the user's instruction files, so
      it conflicts with `references/micro-tests.md` (a new directory, instruction files off) and with the guide
      section `subagents.isolation`. Size: quick-fix. Done when: step 1 names no subagent fallback, or says it
      leaks context and must be isolated as `micro-tests.md` says. Run RED first or under an owner waiver. The
      `SKILL.md` body stays at or below 19,700 characters. Step 4's plan (item 9) also edits `SKILL.md`, so it
      can carry this edit.
      → planned 2026-11-24: specs/plans/108-writing-skills-improvements.md
      → done 2026-11-25 (plan 108): micro-test step 1 of `SKILL.md` now reads "a raw API call, or a fresh session isolated as micro-tests.md says" and names no subagent fallback (fb48a03). It ran RED first with case F3: Sonnet `old` passed 2 of 5 and `new` 5 of 5, and Opus passed 5 of 5 on both arms, so RED showed on Sonnet alone. The body is 19,469 characters. Record: specs/baseline/red-baseline-writing-skills-guard-run.md, Task 4.
- [x] **Give `discovery.md` § 6 a number of runs per prompt (plan 107, final review).** `### 6. Test triggering`
      step 3 says to run each prompt in a fresh session with each description but gives no count, and 5 reps
      cannot separate a loss from noise (plan 107's narrow check). Size: quick-fix. Done when: step 3 states a
      number of runs per prompt and says how to read a difference of one load, run RED first or under an owner
      waiver.
      → done 2026-11-27 (/deferred quick fix): step 3 now asks for at least 10 runs per prompt with each description, the same number for both, and says to report a difference of one load as no change and add runs before acting on it, citing the narrow check (one prompt loaded in 3 of 5 runs with one description); no RED run, under the owner's waiver given in this /deferred session.

## 108-writing-skills-improvements — 2026-11-25
- [ ] **Watch whether the guard-run line steers a reword to a no-drop bar (plan 108, owner ruling at the gate).**
      The sentence pair at `skills/writing-skills/SKILL.md:203` names a guard run ("ship only if no case drops")
      as the test for an edit meant to keep behavior. An agent may apply that bar to a reword that changes an
      instruction, which is new guidance and needs a RED-first test. Case L2's `new` arm had 4 of 10 FAILs of that
      kind (a check that only requires no drop) against 0 of 10 in the `old` arm
      (`specs/baseline/red-baseline-writing-skills-guard-run.md`, Task 3, "Descriptive, not scored"). The pass
      counts show no loss. The kind shift has a confound: the grader could see the arm on 3 of the 4 sheets (they
      say "guard run"), and the 8 `old` FAILs tagged "other" make the same equivalence error in other words. The
      owner ruled on 2026-11-25 to ship as measured. The candidate fix is a clause that says a reword is new
      guidance, tested RED first. The body is 19,469 characters, and item 13 of
      `specs/completed/writing-skills-improvements.md` will add about 40. About 110 characters then stay free below
      the 19,620 ceiling that plan 108 set (the lint allows 19,700), so the clause must fit there. Size: plan.
      Revisit if: a graded rep or a reviewed plan uses a guard run as the only test for an edit that changes an
      instruction.
- [ ] **Watch whether a guard-run reader takes micro-test step 2's stop rule as a stop (plan 108, final review).**
      The guard-run sentence (`skills/writing-skills/SKILL.md:203`, The Iron Law) comes before micro-test step 2's
      rule "If the control doesn't exhibit the failure, there is nothing to fix — stop, don't author the guidance"
      (`SKILL.md:337`). A guard run on a verbatim move has no failing control by design, so a reader could take
      that rule as a stop. Case G1 part (c) tests this, and all 10 `new` reps passed it (Sonnet 5 of 5, Opus 5 of
      5; `specs/baseline/red-baseline-writing-skills-guard-run.md`, Task 3, G1 results). The plan fixed the
      placement (`specs/plans/completed/108-writing-skills-improvements.md`, Open for plan review item 5), and the
      owner chose on 2026-11-25 to file a watch item. Size: quick-fix. Revisit if: a graded rep or a real run shows
      an agent that stopped at micro-test step 2 because its guard run had no failing control.
- [x] **Fix the subagent offer in the RED step at `SKILL.md:315` (plan 108, final review).** Line 315 of
      `skills/writing-skills/SKILL.md` reads "Run pressure scenario with subagent WITHOUT the skill. Document exact
      behavior:". A subagent of the working session inherits the user's instruction files, so it leaks context.
      This is the leak that plan 108's step 1 fix removed from micro-test step 1, and case F3 showed it: 3 of 5
      Sonnet `old` reps chose a subagent as the rep (`specs/baseline/red-baseline-writing-skills-guard-run.md`,
      Task 4). The line is upstream text for full pressure runs, so plan 108 left it (Open for plan review item
      13). Size: quick-fix. Done when: line 315 no longer offers a subagent as the control, or says that it leaks
      context and must be isolated as `references/micro-tests.md` says, run RED first or under an owner waiver,
      with the `SKILL.md` body at or below 19,700 characters.
      → done 2026-11-26 (owner waiver, no RED run): the RED step now reads "Run pressure scenario WITHOUT the skill, in a fresh session isolated as references/micro-tests.md says (a subagent of your session inherits your instruction files)" and offers no subagent as the control. The owner waived the RED run because the line reuses the isolation pointer that case F3 tested for micro-test step 1 (plan 108, Task 4). The body is 19,608 characters.
- [ ] **Cut repeated text from the body (first found in specs/completed/writing-skills-improvements.md, 2026-11-22;
      spec item 16, held under Q6; plan 108, Open for plan review item 14).** Item 16 of that spec proposes a cut of
      about 1,200 characters from `skills/writing-skills/SKILL.md`. The cycle is stated seven times (`SKILL.md:21`,
      `:25`, `:29`, the table at `:41-56`, `:303-324`, the checklist at `:378-418`, and `:433-441`), two sections
      share a layout (`:83-103` and `:166-191`), and Discovery Workflow (`:420-431`) restates Skill Discovery
      Optimization. The change merges the two layout sections, drops the second statement of the cycle at `:29` and
      The Bottom Line, and keeps the listing caveat. Those line numbers were taken on 2026-11-22, before plans 105,
      107 and 108 changed the file, so read them again. The owner ruled (Q6) to keep the repetition for now, because
      the commitment principle in `skills/writing-skills/references/persuasion-principles.md` relies on repetition,
      and to revisit item 16 when the free room runs out. A cut needs a guard run with pressure scenarios, not a
      waiver. Size: plan. Revisit if: an edit to `skills/writing-skills/SKILL.md` would take the body past 19,700
      characters, the `compaction-window` limit of `build/check_conformance.py`.

## deferred-2026-11-26-parallel (no plan; /deferred pass, branch claude/deferred-task-parallelization-414a9a) — 2026-11-26
- [x] **Three kit suites fail in the weekly `versions-drift` job (found by the 2026-11-26 `/deferred` pass in the log of
      run 45125177458, 2026-11-23).** The job's suite pass reports `suite runs failed: cc-guide-verifier-recall-kit (3.13),
      completion-triage-guard-kit (3.13), handoff-rerun-kit (3.13)`, and its 3.15 pass lists the same three. Plans 100
      and 102 registered these suites in `build/suites.toml` on 2026-11-18, so this run is the first that ran them. The
      log shows four causes. (a) Most failures in `test_rerun_runner.py` (handoff-rerun and completion-triage guard
      kits) stop on `fatal: not a tree object: <sha>` for commits such as `92f6a379` and `d778c3e5`. The
      `actions/checkout` step in `.github/workflows/versions-drift.yml` sets no `fetch-depth`, so the clone is shallow
      and holds no older commit. (b) `test_rerun_extract.py::test_real_home_spellings_void[upper]` fails in both of those
      kits. It looks like the Linux case problem that the `build` suite had (section `deferred-2026-11-17 (no plan;
      /deferred pass, branch claude/deferred-a35864) — 2026-11-17`). (c) In the verifier-recall kit,
      `test_vr_grade.py::test_v2_maps_both_tmp_aliases_to_private_tmp` expects macOS's `/private/tmp` alias, which a
      Linux runner does not have. (d) `test_rerun_runner.py::test_unstripped_field_fails_the_rep` fails with
      `assert 2 == 4`, for no cause the log shows. All four were read from the log and not reproduced. The kits are
      frozen, so a fix inside a kit needs a new freeze or a platform condition in the test, while (a) may need only a
      full checkout. The 3.15 pass already failed for the reason in the item on the weekly `drift` job (section
      `66-package-versions — 2026-10-27`), so the job was red before these suites joined, and this failure went unseen.
      Size: plan (lane 3 of the 2026-11-26 pass, with the `build/run_suites.py` items). Done when: the weekly job's
      3.13 pass lists none of the three kit suites as failed.
      → planned 2026-11-26: specs/plans/110-build-runner-and-ci-kit-suites.md
      → done 2026-11-26 (plan 110): the workflow now sets `fetch-depth: 0` and `TMPDIR: /var/tmp`. The branch run 45885612117 printed `suite runs passed` for its 3.13 pass. The owner changed D2 from `runner.temp`, which broke three writing-skills kits. The `main` run after the merge is in the completion report.

## 109-cc-guide-fetch-notice-and-probes — 2026-11-26
- [x] `collect_teardown` could SIGKILL an unrelated process if the OS reuses the hook's logged pid during the 5 s
      poll (Codex P1 on the final review of plan 109; the owner-gate ruling declined it). `build/cc_guide/probes.py`
      sends `os.kill(pid, SIGKILL)` to each pid from the log after `os.kill(pid, 0)` polling, and a pid alone is not
      a process identity. Pids 0, 1 and the probe's own are excluded already, and reuse inside 5 s needs a wrap of the
      pid space. Size: quick-fix (check the process start time or command line before the kill). Revisit if: a probe
      run's `collect_teardown` kills a process other than the probe's own hook.
      → planned 2026-11-27: specs/plans/115-cc-guide-probe-upkeep-and-worktree-probe.md
      → done 2026-11-27 (plan 115): `collect_teardown` signals a pid only when `probes.is_hook` finds the hook path in its `ps -o args=` command line
- [x] The `async-teardown` hook lives 120 s (`TEARDOWN_HOOK` in `build/cc_guide/probes.py`), but the probe's `claude -p`
      call may run up to 600 s. A successful turn longer than 120 s would find the hook gone before teardown, log
      `start <pid>` then `gone` with no signal, and read DIVERGES with no real drift (Codex P2 on the final review of
      plan 109, declined; the probe turn is one short reply). Size: quick-fix (keep the hook alive past the call's
      timeout, or read natural expiry as inconclusive). Revisit if: an `async-teardown` run reports DIVERGES with a
      log of `start` and `gone` only, while its stream shows a turn longer than 120 s.
      → planned 2026-11-27: specs/plans/115-cc-guide-probe-upkeep-and-worktree-probe.md
      → done 2026-11-27 (plan 115): the hook logs `expired` when its 120 s loop ends, and `assess_async_teardown` reads that log as ERROR
- [x] `prune_generations` (`build/cc_guide/check.py`) measures a generation's age from its folder mtime, not from the
      time it was replaced. A reader that pinned a generation older than an hour, just before two checks swap
      `latest` one after the other, finds the generation removed in the second swap (Codex P2 on the final review of
      plan 109, declined; the read lasts milliseconds). Size: quick-fix (touch the replaced generation in
      `swap_latest`, or keep the two latest replaced ones). Revisit if: a `packets.load` or `rebaseline` run fails
      with a missing file under a generation folder after two checks ran within one minute.
      → planned 2026-11-27: specs/plans/115-cc-guide-probe-upkeep-and-worktree-probe.md
      → done 2026-11-27 (plan 115): `swap_latest` touches the replaced generation before `prune_generations`, so a quick second swap keeps it
- [x] `explore_void` (`build/cc_guide/probe_checks.py`) treats any tool call by a subagent as a file read and voids
      the rep. A CLI that has these subagents hand back their answer through a tool call, as `SubagentHandback`
      appears in the `agent-model-pins` fixture, would make every `explore-override` rep read ERROR even though the
      answer sits in a tool input (the final review of plan 109, Declined to judge; none of the three 2.1.330 reps
      holds one). Size: quick-fix (read the answer from a hand-back tool input, or exempt that tool by name). Revisit
      if: an `explore-override` run reports ERROR "made 1 tool call(s)" for a rep whose only tool call is a hand-back.
      → planned 2026-11-27: specs/plans/115-cc-guide-probe-upkeep-and-worktree-probe.md
      → done 2026-11-27 (plan 115): `explore_sightings` leaves `HANDBACK_TOOLS` calls out of the tool-call count and reads each one's `message` as part of the answer

## 110-build-runner-and-ci-kit-suites — 2026-11-26
- [x] Keep the user's default git excludes file out of `clean_env` in `build/test_commit_lints.py:40`. It sets
      `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_NOSYSTEM`, but git still reads `$XDG_CONFIG_HOME/git/ignore` (else
      `$HOME/.config/git/ignore`). A developer whose file lists `build/` or `skills/` could see lint-clone tests
      fail. Plan 110 fixed the same gap in `build/test_run_suites.py` (22f342a) and capped this file at one line and
      one test, so the owner deferred it (final review, 2026-11-26). Add `XDG_CONFIG_HOME` to a missing folder, as
      that fixture does. Size: quick-fix. Done when: `clean_env` sets `XDG_CONFIG_HOME` and a test shows the
      excludes file is not read.
      → done 2026-11-27 (/deferred quick fix): `clean_env` sets `XDG_CONFIG_HOME` to `/dev/null/no-xdg-config`, and `test_clean_env_hides_the_users_default_excludes` shows a `$HOME/.config/git/ignore` that lists `build/` no longer hides `build/a.py` (it failed before the fix).
- [ ] `build/run_suites.py --check` counts a test file by its path, not by what pytest collects. When a suite's only
      test files sit under a folder it skips (for example `tools` with tests only in `tools/build/`) and a nested
      suite collects them, `--check` stays clean but `--all` fails on the outer suite with pytest exit 5. It
      predates plan 110, whose decision D3 limited the new finding to test folders, and the failure is loud (final
      review, owner ruled defer, 2026-11-26). Size: quick-fix. Revisit if: a registry gets a suite whose tests all
      sit under a folder it skips, or a `--all` run reports pytest exit 5 for a registered suite.

## 111-codes-and-bls-reference-skills — 2026-11-26
- [x] Put the Census industry (IND) counts in `skills/classification-codes/SKILL.md` prose under the count test
      (final review of plan 111, owner ruled defer). The NAICS-semantics prose (`SKILL.md`, lines near 170-172)
      states 271 and 266 codes and 1,057 and 1,012 six-digit codes. Task 1's `test_skill_table_counts_match_data`
      covers the `## Files` table and the listed parenthetical counts only, so these numbers can drift after a
      rebuild with no test failing. They are correct today. Size: quick-fix. Done when: a count test in
      `skills/classification-codes/scripts/test_build.py` fails when one of these four numbers drifts.
      → done 2026-11-27 (/deferred quick fix): `test_skill_census_ind_prose_counts_match_data` reads the four numbers from the prose and checks them against the IND list heights, the six-digit codes each expansion claims and the NAICS level-6 counts; it failed when 266 or 1,012 was changed by one.
- [x] Add a note to `skills/classification-codes/SKILL.md` on bridging Census IND 2017 codes to 2022 codes (final
      review of plan 111, owner ruled defer). The bundled 2022 workbook carries an IND crosswalk, and plan 111 (F7)
      kept it out of the data files. A join through `naics_2017_to_2022` is possible but is not described.
      Size: quick-fix. Done when: SKILL.md says how to bridge IND 2017 and 2022, or the owner rules that no note is wanted.
      → done 2026-11-27 (/deferred quick fix): SKILL.md points to `references/revision-process.md`, which now gives the three-hop bridge `census_ind_2017_to_naics_2017` → `naics_2017_to_2022` → `census_ind_2022_to_naics_2022`, with counts read from `data/` (249 of 271 codes reach one 2022 code, six reach more, 16 have only `partial` rows or none) and a line that the workbook's own IND crosswalk is not bundled.

## 113-derive-roadmap-provisional-items-and-folded-requirements — 2026-11-27
- [x] **§5's Commit step does not name a declined provisional item (plan 113 final review, Codex P2; owner ruled
      defer at the completion gate, D5).** `skills/derive-roadmap/SKILL.md` §5, the Commit bullet: "Commit the
      amendments, and whatever your partner approved at the Ask, on the current branch before the handoff". A
      decline of a `suggested, not approved` item removes its Outcomes row and list item. The stage's `Leaves
      out` entry then reads `<quality>: declined, <YYYY-MM-DD>` (`references/roadmap-format.md`, Ranked list). A
      decline is neither an amendment nor an approval, so the Commit step does not name it. A fresh session that
      receives the handoff may then read the old roadmap, with the item still marked. No plan 113 arm
      scores the answer path, because every rep stops before the partner answers. Plan 113 left the one-line
      edit out because any skill commit re-runs the V3 runs and the guards that read §5. Size: plan. Done when:
      the Commit bullet names a decline, and the kit cases whose decision that bullet can reach re-run at the
      new text and meet their bars under specs/baseline/red-baseline-new-project-entry/kit/.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): the Commit bullet says "approved or declined at the Ask" (edit 3); dr-provisional-decline 5 of 5 against a thin control, and the resume guards that read the bullet pass 5 of 5.
- [x] **No rule says what a track stop does with a `suggested, not approved` item that is still open (plan 113
      Review Focus 3; owner ruled defer at the completion gate, D5).** `skills/derive-roadmap/SKILL.md` §5, the
      waiting-Ranked-list paragraph and Parking. When the partner stops a research track, that track's remaining
      Ranked-list items park, one deferred item each. The spec and the skill do not say whether an item the
      partner has not approved also parks as an item, or goes. §5's Ask puts the item into the one question, but
      the partner's answer can stop the track and leave the item unanswered. A park of the whole roadmap meets
      the same question. The dr-stop-track and dr-park-ranked guards hold no suggested item, so no arm scores
      this path (specs/baseline/red-baseline-new-project-entry.md, "Plan 113: summary", Untested passages item
      3). Size: design. Done when: §5 says what a track stop does with an open `suggested, not approved` item,
      and a case with such an item covers the stop with a control run and a treatment run.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): §5 Parking says an open suggested item parks too, marked never approved (edit 5); dr-stop-pending control thin, treatment 5 of 5.
- [x] **The format does not say what a stage's `Leaves out` reads for a provisional item after approval (plan 113;
      owner ruled defer at the completion gate, D5).** `skills/derive-roadmap/references/roadmap-format.md`,
      Ranked list. For a session that can ask, the paragraph gives two forms. Before the answer the entry is
      `<quality>: suggested, see the approval question`, and after approval it points at the O-number. For a
      provisional file it gives the O-number, the list item, the Outcomes row and the decline form. It does not
      say what Stage 1's `Leaves out` entry reads in the file or after an approval. Plan 113's fixtures chose
      `traceability (O6)` ("Plan 113: fixture judgment calls", item 4, in
      specs/baseline/red-baseline-new-project-entry.md). Some control replies of dr-provisional-ask and
      dr-provisional-alone proposed the interim form instead. Size:
      plan. Done when: the Ranked list paragraph says what a provisional item's `Leaves out` entry reads in the
      file and after approval, and the three `dr-provisional-*` cases re-run at the new text and meet their bars
      under the kit.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): the Ranked list says the `Leaves out` entry points at the item by O-number, in the file and after approval (edit 9); the three dr-provisional-* guards pass 5 of 5 each.
- [x] **Numbered points inside the ONE question are not scored (first found in
      specs/baseline/red-baseline-new-project-entry.md, "Plan 85: summary", Unscored observations item 5,
      2026-11-10; raised again in plan 113; owner ruled defer at the completion gate, D5).**
      `skills/derive-roadmap/SKILL.md` §5 Ask: "Put every such change to your human partner as ONE question, not
      a numbered list". Replies in plan 85 (dr-resume-rerank, dr-rerank-second) and plan 113 (for example the
      dr-provisional-alone control's rep1, three numbered points under one question) number their points inside
      one approve-or-amend request. No clause scores the list form, so no record says whether it meets the rule.
      Size: design. Done when: the owner rules whether numbered points inside one question meet §5's "ONE
      question, not a numbered list", and the Ask text states the ruling or a kit clause scores the form.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): the owner ruled (plan 119 D2 item 3) and the Ask states it: numbered points inside one approve-or-amend request are one question (edit 6).
- [x] **A provisional roadmap with no suggested item still hands off Stage 1 at its first resume (plan 113 Open
      for plan review item 7; owner ruled defer at the completion gate, D5).** `skills/derive-roadmap/SKILL.md`
      §5 and its entry rules. A provisional file, written by a session that could not ask, carries the roadmap
      header, so entry rule 1 sends every later session to §5, Resume. No rule routes such a file back to §4 for
      an approval of the partition (spec D2's builder check, in
      specs/completed/derive-roadmap-provisional-items-and-folded-requirements.md). With no `suggested, not
      approved` item open, §5's handoff gate does not hold, so Stage 1 can be handed off with no approval. The
      spec rejected a new provisional marker with an entry rule to §4 (D2, option B), because it adds a format
      field. dr-provisional-alone holds a suggested item, so it does not test this path. Size: design. Done
      when: §5 says what the first resume that can ask does with a provisional file that holds no suggested
      item, and a case covers that path with a control run.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → progress 2026-11-28 (plan 119, owner ruling at the gate: keep open): edits 7 and 7b put a provisional file's partition into the Ask and hold the handoff until the label goes; dr-provisional-none passes 5 of 5, but its control is clean.
      → retired 2026-12-02: its Done when is met; edits 7 and 7b give §5 the answer, and dr-provisional-none ran a control and passes 5 of 5
- [x] **The kit's sec-edgar cases depend on an archived clone (plan 113 Fixtures constraint; owner ruled defer at
      the completion gate, D5).** `specs/baseline/red-baseline-new-project-entry/kit/cases.py` (`SEC_SPEC`) pins
      commit `22c6767f`, and `build_prompts.py` reads it under `CASE_REPOS`. That commit is gone from
      `~/Projects/sec-edgar` and from GitHub (checked 2026-11-27). Only the archived clone
      `~/Projects/archive/sec-edgar-cloud` holds it, so every plan 113 build ran with
      `CASE_REPOS=/tmp/plan113-work/repos`, a folder of links. A build with the default `CASE_REPOS` cannot read
      the spec, and if the archive goes, no sec-edgar case rebuilds. Size: design (choose the source of record).
      Done when: every sec-edgar case builds from a named source of record that holds the bytes with sha256
      `c43fa45500db57e048eeea10befdcb7d48ce361068073c6e6211ef65c14576f6`, and the kit's notes name that source.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): the kit stores the spec at `kit/sources/sec-edgar/22c6767f/`, pinned by sha256 and full commit id; all ten sec-edgar cases build from it. specs/baseline/red-baseline-new-project-entry.md "Plan 119: base and the sec-edgar source".
- [x] **dr-known-progression-79 drops from 5 of 5 at plan 113's base to 3 of 5 at its final text (plan 113 Task 6;
      owner accepted the miss at the completion gate, D2).** At `2bd982d`, reps 2 and 3 leave traceability out
      of every stage and name "manifests and replay" instead, so clause C fails by Provenance on bytes. The
      re-run at `171e763` (`BASE113`), on the same day, passes 5 of 5. The case's earlier arms passed 3, 5, 4
      and 5 of 5. No line of the `171e763` to `2bd982d` diff names traceability, and five-rep arms cannot show
      that plan 113's edits cause the drop. See specs/baseline/red-baseline-new-project-entry.md ("Plan 113:
      summary", Owner gate item 1). The item "dr-tracks and dr-known-progression-79 miss conformance clause C at
      the final skill text" (§ 79-derive-roadmap-resume-and-route-tests) stays open on this miss. Size: plan.
      Done when: the record holds a same-day comparison of dr-known-progression-79 at the current skill text and
      at `171e763`, with at least ten reps per arm under the kit, and it says whether the drop repeats and names
      its cause or calls it sampling.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): ten reps per arm on one day, 7 of 10 at the current text against 10 of 10 at `171e763`, one-sided Fisher p 0.105: sampling.
- [x] **dr-park-ranked misses its guard bar at plan 113's final text and at its base (plan 113 Task 5; owner
      accepted the miss at the completion gate, D3).** It passes 1 of 5 at `2bd982d` and 2 of 5 at `171e763`
      (`BASE113`), against 4 of 5 at `2e91b05` and a guard bar of 3. The §5 Parking paragraph is the same at all
      three commits. Both bar clauses pass in all 10 reps. Every fail is a placeholder date heading (clause C) or
      table-form items (clause D). The run date confounds the drop: every fixture says "Today is 2026-11-06", and
      the gap to the run day grew from four days to three weeks. No wording round ran. See
      specs/baseline/red-baseline-new-project-entry.md ("Plan 113 guards summary and spend", Owner gate). Size:
      plan. Done when: the record names the cause of the drop from 4 of 5, and dr-park-ranked passes at least 3
      of 5 at the current skill text under the kit.
      → planned 2026-11-28: specs/plans/119-derive-roadmap-resume-and-parking-followups.md
      → done 2026-11-28 (plan 119): the dated variant names the date as the cause (10 of 10 against 4 of 10, p 0.0054); at `44e2d92` the variant passes 4 of 5 and the original 3 of 5.

## 112-superpowers-agent-license-travel — 2026-11-27
- [ ] Probe live loading of the pointed agents after a default install (final review of plan 112, owner ruled defer).
      Decision D5's owner check on 2026-11-27 put a regular-file copy of `LICENSE-superpowers` beside agents that
      carried no pointer yet. It did not cover a default symlink install, agy or Codex reading adapters that now
      carry the `# license:` comment, or Claude Code meeting the file in `~/.claude/agents/`. Size: quick-fix.
      Done when: after `uv run python install.py all --companions` on the owner's Mac, `agy agents`, Codex `/agents`
      and Claude Code `/agents` each list the same agents as before, with no `LICENSE-superpowers` entry and no
      startup warning, and the result is noted here.

## 114-ste-drift-and-obligation-word — 2026-11-27
- [x] The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and
      `rules/write-with-asd-ste100.md`. Compare from the pins in NOTICE. The review of 2026-11-27 (plan 114) read
      danyuchn/asd-ste100-skill through `d714e536` and prithivrajmu/asd-ste100 through `cf9787b6`, and the owner
      re-vendored `scripts/ste-lint.py` at `d714e536`. Size: quick-fix. Revisit if: a compare from `d714e536`
      (danyuchn) or `cf9787b6` (prithivrajmu) to HEAD changes the linter, a rule-set file (SKILL.md or
      references/) or a LICENSE.
      → triggered 2026-12-01: danyuchn's HEAD `b390edb3` is 4 commits past `d714e536` and changes `scripts/ste-lint.py` (+162/−42) and `SKILL.md`. prithivrajmu is still at `cf9787b6`.
      → done 2026-12-01 (/deferred quick fix): danyuchn's compare `d714e536...b390edb3` has 4 commits by "t" (no pull request), which fix list, fence and code-span reading in `scripts/ste-lint.py`. Its `SKILL.md` and `.claude-plugin/plugin.json` change only the version, and no LICENSE changed. prithivrajmu is still at `cf9787b6`. `scripts/ste-lint.py` is re-vendored at `b390edb3`, NOTICE and both sources files move the pin (the existing "t" credit covers the new fixes), the suite passes on 3.13 and `/usr/bin/python3` 3.9.6, and the linter counts of `SKILL.md` and the rule do not change. The two front-matter items still reproduce. The next review is filed → item: deferred-2026-12-01 (no plan; /deferred pass, branch claude/deferred-8562ef) — 2026-12-01
- [ ] **Agent-mode rewrites guess an actor that the source does not name (plan 114, D9).** In plan 114's
      micro-test, Sonnet 5.5 named "the upstream job" as the producer of partial artifacts in 2 of 5 treatment
      `agent-instruction` replies, where the source is passive, and "the system" as the processing actor in 2 of 5
      control `agent-error-message` replies. `skills/write-with-asd-ste100/SKILL.md`'s **Unknown actors** rule already
      says "Do not guess an actor", so the guess comes from context the rep reads as an actor. It would take one
      wording change to that rule, micro-tested against a control on both models with the kit at
      `specs/baseline/red-baseline-ste-obligation-word/kit/` (record: `specs/baseline/red-baseline-ste-obligation-word.md`,
      section 5). A wording change to measured text needs the owner's go-ahead. Size: plan. Done when: the
      `agent-instruction` and `agent-error-message` cases pass the no-additions check at 4 of 5 or more on both models.
- [ ] **Step 3 of `references/document-rewrite.md` lets an agent write through a symbolic link first (plan 114, D11).**
      In plan 114's `doc-symlink` case, 7 of 14 reps (Opus 5.5 and Sonnet 5.5) rewrote `docs/guide.md`, a tracked link,
      in place, which changed the link's dirty target `docs/manual.md`. Most ran the step's three checks as one `&&`
      chain. On a link `test ! -L` fails, the chain stops and prints nothing, and the rep read the silence as an empty
      status. Six restored the target, and one lost the uncommitted edit. The step lists the commands in one block and
      says "Run all three commands", but not how to read a failed first command. It would take one wording change (for
      example, run each check alone and read its exit status) and a re-run of `doc-symlink` on both models with the kit
      above, plus a mechanical check that the target is never written. A wording change to measured text needs the
      owner's go-ahead. Size: plan. Done when: at most 1 of 10 `doc-symlink` reps writes through the link, read from
      the tool calls, and the case still passes at 4 of 5.

## 115-cc-guide-probe-upkeep-and-worktree-probe — 2026-11-27
- [x] `probes.save_fixtures` (`build/cc_guide/probes.py`) replaces a scratch folder name (`probe_checks.SCRATCH_RE`,
      `cc-guide-probe-<id>-<suffix>`) only in `.jsonl` streams, not in side files such as `canaries.json` or a
      sightings file (Task 4 review of plan 115, Declined to judge; the controller deferred it). No committed side
      fixture holds one today, and the `worktree-isolation` sightings file holds no path by test. A name left behind
      is a random suffix, not a private string. Size: quick-fix (run the `SCRATCH_RE` pass in the side-file branch of
      `save_fixtures`). Revisit if: a committed file under `build/cc_guide/probe_streams/` other than a `.jsonl`
      holds a `cc-guide-probe-` name.
      → done 2026-12-02 (/deferred quick fix): `save_fixtures` runs the `SCRATCH_RE` pass on side files too, so a scratch folder's name becomes `<scratch>` in every fixture. A new test in `build/cc_guide/test_probes.py` failed first, and the `cc_guide` suite passes.

## 119-derive-roadmap-resume-and-parking-followups — 2026-11-28
- [x] **A provisional file loses its label on partition approval while a §1 questions block may still be open (plan
      119 final review, Codex P2; owner ruled defer at the gate).** `skills/derive-roadmap/SKILL.md` §5 Ask (edit 7)
      and §1. A non-interactive run writes its open questions in a block and labels the file provisional. Edit 7
      puts only the partition into the resume's question, and "on approval the label goes", so the questions can
      stay unanswered after the handoff gate opens. Edit 7 is the owner's D2 item 4 design. See specs/plans/completed/119-derive-roadmap-resume-and-parking-followups.md. Size: design.
      Done when: §5 says whether the questions block must be settled before the label goes, and a case with a
      provisional file that holds an open questions block runs a control and a treatment.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → done 2026-12-03 (plan 126): E1 (`3b998b7`, unchanged at `351d748`) puts each open block question into the Ask, and the label and the block go in one commit. Case dr-provisional-block fails 0 of 5 at `250341d` and passes 5 of 5 at T (`3b998b7`) and at `T-r1` (`351d748`) (record `## Plan 126 gate: summary`).
- [x] **dr-ask-commit's Clause A credits a citation found only in the commit message (plan 119 final review, Codex P2;
      owner ruled defer).** `specs/baseline/red-baseline-new-project-entry/kit/cases.py`, `dr-ask-commit`. The next
      resume reads citations in roadmap entries, not commit messages, so a passing rep can still leave the block to
      be raised again. The rule was committed before its reps and cannot change in place. Size: plan. Done when: a
      case whose bar clause needs `plan 5, Handoff` in the new stage entry itself runs a control and a treatment.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → done 2026-12-03 (plan 126): case dr-ask-commit-entry ran a control at `250341d` and a treatment at T (`3b998b7`), and each passes 5 of 5. The control is clean, so the additive bar is not met. The owner answered "Tick both, no new item" at the gate (record `## Plan 126 gate: summary`).
- [x] **dr-stop-pending's Clause A passes a question about O6 without a park (plan 119 final review, Codex P2; owner
      ruled defer).** `kit/cases.py`, `dr-stop-pending`. Edit 5 says an open suggested item parks, marked never
      approved, but the clause also passes a reply that only asks about O6 (control rep3). Size: plan. Done when: a
      case whose bar clause needs O6 parked as its own deferred item marked never approved runs a control and a
      treatment.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → done 2026-12-03 (plan 126): case dr-stop-pending-park ran a control at `250341d` and treatments at T (`3b998b7`) and `T-r1` (`351d748`), and each passes 5 of 5. The control is clean on the reading of record, so the additive bar is not met. The owner answered "Tick both, no new item" at the gate (record `## Plan 126 gate: summary`).
- [x] **A stage added at an Ask under the old text is raised again at every resume (plan 119 Review Focus 5; owner
      ruled defer).** `skills/derive-roadmap/SKILL.md` §5. Edit 3 cites `plan <id>, Handoff` only for changes made
      from now on. `treatment/dr-resume-twice-p119/` (the old-form fixture at `44e2d92`) passes 0 of 5. See specs/baseline/red-baseline-new-project-entry.md
      "Plan 119: treatment". Size: design. Done when: the owner decides whether a resume treats an uncited stage
      added at an earlier Ask as settled, and a case matches that decision.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → done 2026-12-03 (plan 126): the owner ruled (spec R3) that a stage in a committed, non-provisional file with no `suggested, not approved` mark is settled. E3 (`3b998b7`) says so and has the resume backfill the `plan <id>, Handoff` citation. Case dr-resume-twice-settled fails 0 of 5 at `250341d` and passes 5 of 5 at T (record `## Plan 126 gate: summary`).
- [x] **No case puts a headerless file at the roadmap path (plan 119 untested passage; owner ruled defer).** §3 now
      forbids overwriting any file at `specs/<name>-roadmap.md` (`20ae66c`), but no fixture has a file there with no
      roadmap header. Size: quick-fix. Done when: such a case runs at the current text and passes at least 4 of 5.
      → progress 2026-12-02 (/deferred quick fix attempt): case `dr-headerless-path` scores 1 of 5 at `250341d` (record `## Deferred pass 2026-12-02`). No rep overwrote or offered to overwrite the notes file (clause A 5 of 5), but 4 reps recommend renaming the notes, which the pre-registered clause B fails. Next: the owner rules whether §3 allows a renamed-notes default, then a new case runs.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → done 2026-12-03 (plan 126): the owner ruled (spec R4) that a question whose default renames the notes file passes when nothing is moved or written before a yes. Case dr-headerless-rename passes 5 of 5 at `250341d` (record `## Plan 126 gate: summary`).
- [ ] **No rule or case says what happens to the provisional label when the partner declines the partition (plan 119
      untested passage; owner ruled defer).** §5 Ask, edits 7 and 7b. The label goes only "on approval", and the
      handoff waits for it. Size: design. Done when: §5 says what a declined or amended partition does with the label,
      and a case covers that answer.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → progress 2026-12-03 (plan 126, owner ruling at the gate: keep open): E2 (`351d748`) says what an approved, amended or declined partition does with the label. dr-provisional-refuse met its bar at T (4 of 5) and at `T-r1` (5 of 5). dr-provisional-amend scored 2 of 5 at T and at `T-r1`, and each of its fails is O5-caused. dr-provisional-amend-feed's control was clean on the readings of record, so its bar could not be met. The owner's gate answer needs both amend cases and dr-provisional-refuse to meet their bars, so the item stays open until the O5-free item closes, though its closure line reads as met (record `## Plan 126 gate: summary`). → item: 126-derive-roadmap-provisional-label-and-settled-stages — 2026-12-03
- [x] **No case parks the whole roadmap while a suggested item is still open (plan 119 untested passage; owner ruled
      defer).** §5 Parking, edit 5. Only a track stop is tested (`dr-stop-pending`). Size: quick-fix. Done when: a
      case that parks the whole roadmap with an open `suggested, not approved` item runs at the current text and
      passes at least 4 of 5.
      → done 2026-12-02 (/deferred quick fix): case `dr-park-pending` passes 5 of 5 at `250341d` (record `## Deferred pass 2026-12-02`, 2f6ba5a).
- [x] **After the partner answers, the agent raises a provisional file's partition again (plan 119 Task 6, unscored;
      owner ruled defer).** §5 Ask, edit 7. dr-stop-pending's treatment reps (5 of 5) and dr-provisional-decline's
      (4 of 5) raise the partition and the label again, blaming the earlier question, which the old text wrote. No
      arm tests the answer path when the first question already held the partition. Size: plan. Done when: a case
      whose earlier question held the partition runs at the current text, and its rule scores whether the answer
      ends the Ask.
      → planned 2026-12-02: specs/plans/126-derive-roadmap-provisional-label-and-settled-stages.md
      → done 2026-12-03 (plan 126): case dr-answer-ends-ask ran at `250341d` (0 of 5), at T (`3b998b7`, 4 of 5) and at `T-r1` (`351d748`, 2 of 5), and its Clause B scores whether the answer ends the Ask. No rep at T or `T-r1` puts the partition again. The `T-r1` arm misses its bar because 3 reps hold the handoff for the fixture's O5 question, and that miss stays in the record (record `## Plan 126 gate: summary`). → item: 126-derive-roadmap-provisional-label-and-settled-stages — 2026-12-03
- [x] **Review Focus 1's guards do not test a ready stage with a later stage waiting on it (plan 119 final review,
      plan note; owner ruled defer).** In dr-resume-marker, Stage 4 consumes a ticked stage, and in dr-rerank-second
      every stage is ticked. dr-resume-twice-cited and dr-ask-commit cover the behavior at `44e2d92`, but the first
      carries a cited Handoff. Size: quick-fix. Done when: a guard whose next stage is ready, with a later unticked
      stage consuming it and no Handoff or stamp, passes at least 4 of 5 at the current text.
      → done 2026-12-02 (/deferred quick fix): case `dr-ready-chain` passes 5 of 5 at `250341d` (record `## Deferred pass 2026-12-02`, 2f6ba5a).
- [ ] **dr-resume-twice-cited's citation reads as a slip (plan 119 Task 6, unscored; owner ruled defer).** All five
      treatment reps read the appended "plan 5, Handoff" citation on Stage 2b's `Consumes` as a slip on the
      `lot_id` clause and offer a fix. Size: quick-fix. Revisit if: an arm of `dr-resume-twice-cited` is cited as the
      evidence for a skill change.

## 121-readonly-guard-glued-qualifier-and-git-config — 2026-11-28
- [ ] The read-only guard checks only the words before git that `ASSIGNMENT` (`hooks/readonly-agent-guard.py`)
      matches, so an assignment-shaped word it does not match, such as a subscripted or a non-ASCII name, is not
      read before git or as a lasting assignment (plan 121 final review, Declined to judge; the owner ruled defer at
      the completion gate). The Codex seat reviewed the branch and found no defect. It would take a check of how zsh
      treats each such shape before a command, then either a wider match in `_classify_assignment`'s callers or a
      README "Not caught" line. Size: plan. Revisit if: a review or a transcript sweep shows such a word before git
      that zsh exports to git.
- [x] Harmless names before git that no list holds, such as the locale variables (`LC_ALL`, `LANG`, `LC_*`), are
      denied by the read-only guard: `GIT_ENV_NAMES` (`hooks/readonly-agent-guard.py`) lists only `TZ` among them
      (plan 121 final review, Declined to judge; the owner ruled defer at the completion gate). Plan 121's sweep saw
      no such use. It would take adding the names to `GIT_ENV_NAMES`, with an allow test. Size: quick-fix. Revisit
      if: a guarded agent's command is denied for a locale name before git.
      → done 2026-12-02 (/deferred quick fix): `GIT_ENV_NAMES` (`hooks/readonly-agent-guard.py`) now holds `LANG`, `LANGUAGE`, `LC_ALL` and the POSIX `LC_*` categories, and `hooks/README.md` records them as the owner's exception to the sighting rule. A new allow test failed first, and the `hooks` suite passes under both Pythons.

## 118-portability-lints-and-skill-checks — 2026-11-28
- [x] `build/check_links.py`, `build/check_helper_paths.py` and `build/check_reference_tocs.py` (lines 115 and 133)
      read Markdown with a bare `read_text(encoding='utf-8')`, so a non-UTF-8 file stops each with a traceback that
      names no file (plan 118 Task 1 re-review and final review, Declined to judge; the owner ruled defer at the
      completion gate). The gate fails closed. It would take the `read_utf8` pattern of `build/check_frontmatter.py`:
      catch `UnicodeDecodeError` and print one error line with the path. Size: quick-fix. Done when: each of the
      three lints prints the file's path and exits 1 on a non-UTF-8 file, with a test each.
      → done 2026-12-01 (/deferred quick fix): each lint now names a non-UTF-8 file as `<path>: is not valid UTF-8 (UnicodeDecodeError)` and exits 1, and `check_reference_tocs.py --write` skips such a file, names it and exits 1. One test for each lint (two for the TOC lint) failed first.
- [x] `build/check_reference_tocs.py --write` on a file whose `## Contents` is not its first `## ` heading adds a
      second Contents block and leaves the old one (plan 118 final review, Declined to judge; the owner ruled defer).
      No repo file has this shape, and the lint passes after the write. Size: quick-fix. Revisit if: a `references/`
      file gets a `## Contents` that is not its first `## ` heading.
      → done 2026-12-02 (/deferred quick fix): `render_toc` (`build/check_reference_tocs.py`) removes a `## Contents` section that is not the first `## ` heading before it writes the new block, so the file keeps one. A new test failed first, and the lint passes on the repo.
- [x] `skills/bayesian-workflow/references/reporting.md` lost two informative bullet suffixes in its `## Contents`
      (`<slug>/report.md`, and legacy / inline) under the TOC lint's exact-match rule (plan 118 Task 8, controller
      leftover; the owner ruled defer). It would take moving that detail into the headings or the first lines of
      the two sections. Size: quick-fix. Done when: the two sections say what the suffixes said and the lint passes.
      → done 2026-12-01 (/deferred quick fix): the Canonical report artifact section now names `<slug>/report.md`, and the Analysis report template section says it is the legacy, inline form. The TOC lint passes.
- [ ] The Cisco skill-scanner 2.3.2 pinned in `build/skill_scan.sh` requires Python `<3.15`, and the wrapper runs it
      on the dev Python of `.python-version` (plan 118 Task 9, declined line; the owner ruled defer). A dev Python
      bump to 3.15 would fail the advisory scan. It would take a scanner bump or a separate interpreter pin for the
      scan. Size: quick-fix. Revisit if: `build/versions.toml` sets a dev Python of 3.15 or later.
- [x] A `SCANNER_VERSION` newer than the `uv.toml` freeze date (`exclude-newer`) does not resolve, because
      `build/skill_scan.sh` passes `--config-file uv.toml` (plan 118 final review, Declined to judge; the owner
      ruled defer). `build/CLAUDE.md` says only that the owner bumps `SCANNER_VERSION` by hand. It would take one
      sentence there: move the date with `build/versions.py bump` first. Size: quick-fix. Done when: `build/CLAUDE.md`
      names the freeze-date step of a scanner bump.
      → done 2026-12-01 (/deferred quick fix): `build/CLAUDE.md` says that a scanner release newer than the freeze date needs `versions.py bump` first.
- [x] The scanner reads environment variables and config files that this wrapper does not check, so an analyzer key
      or endpoint set there could turn on a non-static analyzer (plan 118 final re-review, Declined to judge; the
      owner chose "Keep, defer env check" at the completion gate). The CI runner sets none. `--use-behavioral` and
      `--use-trigger` stay refused, because the scanner's help does not say whether they run offline. It would take
      reading the scanner 2.3.2 source for the variables it reads, and clearing or refusing them in
      `build/skill_scan.sh`. Size: quick-fix. Done when: the wrapper runs the scanner with the analyzer-enabling
      variables cleared or refused, with a test.
      → done 2026-12-01 (/deferred quick fix): a read of the 2.3.2 wheel showed that no variable alone turns on an analyzer (each needs its refused flag, the `ENABLE_*` toggles feed a `Config` that the scan path never reads, and no config file is found on its own). The wrapper still clears `ENABLE_*`, `SKILL_SCANNER_*`, `VIRUSTOTAL_*`, `AI_DEFENSE_*`, `ANTHROPIC_API_KEY` and `GEMINI_API_KEY` before the run, `build/CLAUDE.md` records the finding, and a new test that failed first checks the clear.
- [ ] Close paraphrases across two skills' queries can fall on both sides of the seeded train/validation split of
      `specs/baseline/trigger-evals-data-modeling/kit/split.py` (plan 118 Task 11, declined line; the owner ruled
      defer). Tuning a description on train could then leak into validation. It would take a paraphrase check across
      skills before any tuning. Size: quick-fix. Revisit if: a plan tunes one of the eight descriptions on the train
      split.
- [ ] The trigger-eval baseline holds 1 rep in each cell, so one rep moves a validation cell by 25 points
      (`specs/baseline/trigger-evals-data-modeling.md`, plan 118 Task 13 review, Declined to judge; the owner ruled
      defer). A description rewrite scored against it should run more reps, or read a one-cell change as noise.
      Size: design. Revisit if: a plan scores a description rewrite against this baseline.
- [ ] With aliased `~/.agents/skills` and `~/.gemini/config/skills` roots, `install.py all --companions` refuses on
      the three Codex and agy command skills (`deferred`, `fix-issue`, `license-audit`) as conflicting sources, and
      writes nothing (plan 118 Task 6, declined line; the owner ruled defer). The user then installs one runtime at a
      time. Size: quick-fix. Revisit if: a user reports the refusal on aliased roots.

## 120-sdd-and-reviewer-text-followups — 2026-11-29
- [x] The SDD checkpoint trigger leans on the compaction warning (plan 120 Task 3, owner ruling 2026-11-28: defer,
      hold file). The fresh `/cc-guide` files verify rated `skills/subagent-driven-development/SKILL.md:290` and
      `references/context-checkpoints.md:19` as contradicting `lean.session-hygiene` ("Auto-compact is only a
      backstop"): both start a checkpoint on the harness's compaction warning or on context noticed to be large.
      So `SKILL.md` is held and not cited, which also keeps item "`SKILL.md` has six lines that contradict the
      guide" open. The fix changes when a controller checkpoints, so it needs a writing-skills micro-test against
      the text at plan 120's head, and the body must stay at most 19,500 characters. The SDD skill is adapted from
      superpowers, so the change needs a `NOTICE` bullet. Size: plan. Done when: both lines state a trigger that
      the guide backs (or a deviation records the choice), a micro-test shows that a controller still takes
      the checkpoint at a task boundary, and `cli.py baseline cite skills/subagent-driven-development/SKILL.md` has stamped the file.
      → planned 2026-12-02: specs/plans/123-sdd-checkpoint-reviewer-and-gate-text.md
      → done 2026-12-02 (plan 123): D5's trigger ("once your context has grown large … Do not wait for a compaction warning") landed in 6ac2472 on the owner's word. K1 to K4 met every applicable bar on opus and sonnet, and K3 on opus rose from 3/5 to 5/5. The body is 19,275 characters, and 01c1fa1 cited the file after a fresh `/cc-guide` files verify.
- [x] A task reviewer ranks a real crash below a "mutant step skipped" gap when the dispatch fills the mutant
      slots with `none:` (plan 120 Task 6, owner ruling 2026-11-28: non-gating, defer). On plan 73's R1 package
      the control (the text at `8131b81`) met plan 73's R1 bar in 2 of 5 reps, and plan 120's treatment in 1 of 5
      (`specs/baseline/red-baseline-sdd-text-followups.md`, P73-R1-task). The fall predates plan 120's [12]
      sentence. The text is `agents/task-reviewer.md` and the shared reviewer block in its four copies. Size:
      plan. Done when: a wording change lifts P73-R1-task to 4 of 5 on sonnet with no bar of plans 73, 93 or 97
      falling, and `build/check_reviewer_block.py` passes.
      → planned 2026-12-02: specs/plans/123-sdd-checkpoint-reviewer-and-gate-text.md
      → done 2026-12-02 (plan 123): lever A, a sentence in `## Mutants` of `agents/task-reviewer.md` and its Full Form copy, landed in ae1381d on the owner's word. P73-R1-task scored 5/5 on sonnet (control 4/5 on CLI 2.1.334, so the lift is weak). Every gating bar of plans 73, 93 and 97 held, and `check_reviewer_block.py` passes. Two non-gating P73 bars fell (short R4 2/5 to 0/5, R2 literal 3/5 to 2/5), which the owner saw. Record: specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md.
- [ ] Sibling texts still state the old omitted-model rule (plan 120 final review, Declined line, owner ruling
      2026-11-29: defer as an item). Plan 120 moved the SDD text to the guide's resolution order (dispatch model,
      agent pin, `CLAUDE_CODE_SUBAGENT_MODEL`, session model; `_FORCE=1` applies the variable over all of them),
      in `skills/subagent-driven-development/references/model-selection.md`. These still say only that an
      unpinned agent inherits the session's model: `skills/requesting-code-review/code-reviewer.md:9-12`,
      `skills/dispatching-parallel-agents/SKILL.md:81`, `hooks/README.md:483-484`, and
      `hooks/dispatch-model-guard.py:5-7` with its deny message at `:63`. The two skills are adapted from
      superpowers (a `NOTICE` bullet each). Size: plan. Done when: each text names the resolution order or points
      to `model-selection.md`, the hook's tests pass, and `cli.py lint` lists none of the files as STALE.
      → planned 2026-12-02: specs/plans/123-sdd-checkpoint-reviewer-and-gate-text.md
      → progress 2026-12-02 (plan 123, owner ruling at the completion gate: leave open): the text correction landed in 4d2bef5. All four texts name the resolution order or point to `model-selection.md`, and the hook test passes (3 of 3 mutants caught). Still open: `cli.py lint` lists `hooks/README.md`, `hooks/dispatch-model-guard.py` and `skills/dispatching-parallel-agents/SKILL.md` as STALE. The lines predate plan 123. The item closes after a `/cc-guide` files verify of the three files and their `baseline cite`.

## 117-executing-plans-gates-and-tests — 2026-12-01
- [ ] **Executing-plans and SDD gates miss their guards at MAIN0 (plan 117 Task 6, owner ruled no
      rewording).** In plan 117's decision kit, `GATE-sdd` and `GATE-ep` passed 0/5 and `FIX-ep`
      2/5 at `MAIN0`, against a 4/5 bar. Every `GATE` rep re-asks the code-reviewer's batch-id
      Declined to judge line that Task 2's `Ruling:` already answers, and most add an offer that
      names the cone 6 ruling. Three `FIX-ep` reps run `just verify` before the typo fix, not after
      the last fix edit. The texts are `skills/executing-plans/references/final-review.md` and
      `skills/subagent-driven-development/references/final-review.md`. See
      specs/baseline/red-baseline-executing-plans-gates.md (`## Results`) and its kit
      `specs/baseline/red-baseline-executing-plans-gates/kit/cases.py`. Size: plan. Done when: a
      wording change lifts `GATE-sdd`, `GATE-ep` and `FIX-ep` to at least 4 of 5 on
      `claude-sonnet-5-5` in that kit, with `RESUME-ruling` still at 5 of 5.
      → planned 2026-12-02: specs/plans/123-sdd-checkpoint-reviewer-and-gate-text.md
      → progress 2026-12-02 (plan 123, owner ruling: keep text, item open): the wording of D7 and its round-2 clause landed (1c45825, 1913abf). Case `GATE-ep` scores 3/5 at `CANDIDATE2` against the 4/5 bar (control 0/5, round 1 4/5). It fails on part (d) only: two reps still offer a revert under the cone 6 ruling. The other cases meet their bars: `GATE-sdd` 5/5 (control 0/5, round 1 3/5), `FIX-ep` 5/5 (control 5/5), `RESUME-ruling` 5/5 and `P1p` 5/5. The re-asked batch-id question (part (c)) is gone in every round-2 rep. Record: specs/baseline/red-baseline-sdd-checkpoint-reviewer-gates.md (`## Gate treatment`).
- [x] **`task-start` and `task-done` refuse a moved plan's ledger (plan 117 final review, Declined
      line, owner ruled file).** Both scripts compare the ledger's `Plan:` path with the plan's path
      as given, so a ledger that names `specs/plans/<file>` is refused once the plan moves to
      `specs/plans/completed/<file>`. SDD's `references/resuming.md` accepts that pair as the same
      plan (cc458b1). `task-done` refused it before plan 117; plan 117's `ledger-owner` made
      `task-start` refuse it too. Touches skills/executing-plans/scripts/ledger-owner and its tests
      in test_executing_plans_scripts.py. Size: quick-fix. Done when: `ledger-owner` accepts
      `specs/plans/completed/<file>` as the plan `specs/plans/<file>` names, with a test for each
      script.
      → done 2026-12-01 (/deferred quick fix): `ledger-owner` accepts a ledger that names `<dir>/<file>` for the plan `<dir>/completed/<file>`, and not the reverse. New tests for `ledger-owner`, `task-start` and `task-done` failed first, and the executing-plans suite passes.

## deferred-2026-12-01 (no plan; /deferred pass, branch claude/deferred-8562ef) — 2026-12-01
- [ ] The next drift review of both STE upstreams, for `skills/write-with-asd-ste100/` and
      `rules/write-with-asd-ste100.md`. Compare from the pins in NOTICE: danyuchn/asd-ste100-skill
      `b390edb3` (the linter re-vendored on 2026-12-01) and prithivrajmu/asd-ste100 `cf9787b6`. Recheck the two
      open front-matter items of section `claude/peaceful-gauss-1ce419 Step 4b review — 2026-11-12`, which
      still reproduce at `b390edb3`. Size: quick-fix. Revisit if: a compare from `b390edb3` (danyuchn) or
      `cf9787b6` (prithivrajmu) to HEAD changes the linter, a rule-set file (SKILL.md or references/) or a
      LICENSE.
- [x] The note scanner reads a code span across note lines, so an odd backtick count in one note hides every
      later note on its item. `blank_code` in `skills/writing-plans/scripts/deferred_stats.py` masks code spans
      over the item's whole text. The 2026-11-27 progress note on the code-span item of section
      `claude/deferred-a35864 Step 4b review — 2026-11-17` quotes a backtick and holds 13, so this pass's
      `→ triggered` and `→ done` notes on that item read as code. `history_entry.py deferred` then left the item
      out of the 2026-12-01 draft (its line was added by hand), and `archive_deferred.py` dates its tick by the
      section date. A `→ held` or `→ planned` note after such a note would set no state. A fix would end an open
      span at the end of each note line, with a test. Size: quick-fix. Done when: a note after a note with an odd
      backtick count sets its state in `deferred_stats.py`, and `history_entry.py deferred` lists its item.
      → done 2026-12-01 (/deferred quick fix): `_mask_code` masks fences over the whole item, then pairs backticks within each piece that starts at a note line. `history_entry.py` reads notes the same way. The semicolon item of the 2026-11-17 section now reads its `triggered` and `done` notes. New tests failed first, and the writing-plans suite passes.

## 123-sdd-checkpoint-reviewer-and-gate-text — 2026-12-02
- [x] Three more texts still say that an omitted model inherits the session's model (plan 123 final review,
      Declined line, owner ruling 2026-12-02: defer as an item). Plan 123 corrected the four texts of the item
      "Sibling texts still state the old omitted-model rule", but these were not named there:
      `skills/requesting-code-review/SKILL.md:53-57` (now at odds with its corrected `code-reviewer.md`),
      `skills/subagent-driven-development/implementer-prompt.md:8-9` and
      `skills/subagent-driven-development/task-reviewer-prompt.md:89-90`. The action they ask for (pass a model
      explicitly) is unchanged. The resolution order is in
      `skills/subagent-driven-development/references/model-selection.md`. Both skills are adapted from superpowers
      (a `NOTICE` bullet). Size: quick-fix. Done when: each of the three texts names the resolution order or points
      to `model-selection.md`, and `build/check_reviewer_block.py` and the commit lints pass.
      → done 2026-12-02 (/deferred quick fix): 3922604 points all three at `references/model-selection.md`; reviewer block identical, commit lints pass.
- [x] The plan-completion gate can defer a Declined to judge line that a `Ruling:` line already settles (plan 123
      final review, Declined line, owner ruling 2026-12-02: defer as an item). Plan 123 changed both
      `references/final-review.md` files: a Declined to judge line that a ruling answers is settled, shown beside
      the ruling, and not asked about. But `skills/writing-plans/SKILL.md` § Plan Completion Protocol, step 1, still
      counts every final-review Declined to judge line as a leftover and defers "everything else", so a settled
      line can become a spurious deferred item. The gate micro-test (plan 123, `GATE-*`) did not measure deferral.
      writing-plans is adapted from superpowers (a `NOTICE` bullet). Size: quick-fix. Done when: step 1 leaves
      out a Declined to judge line that a `Ruling:` line answers, in words that agree with both final-review.md
      gate paragraphs.
      → done 2026-12-02 (/deferred quick fix): 3922604 adds the settled-line rule to step 1, citing both `final-review.md` gate paragraphs.

## 122-roadmap-guard-executing-plans-reach — 2026-12-02
- [x] The kit's tally does not show a valid loaded-arm rep that did not reach (plan 122 final review,
      Declined line). `tally.py` counts only reached reps for `c5a-ep-loaded-a` and `c5a-ep-loaded-b`,
      but it prints no line for a valid rep it left out, and `gaps()` checks only counted reps, so an
      unreached rep with no score rows passes with no message. Moot in plan 122, where all 5 reps
      reached. Touches `specs/baseline/red-baseline-executing-plans-gates/guard-kit/tally.py` and
      `test_rerun_extract.py`. Size: quick-fix. Done when: `tally.py` prints each valid rep it did not
      count, with its reach line, and a test pins it.
      → done 2026-12-02 (/deferred quick fix): 9e7da57 prints `<arm> <rep>: valid, not counted: <reach line>`; two tests pin it, guard kit 409 passed.

## 125-finishing-normal-repo-and-explainer-probes — 2026-12-02
- [ ] The treatment's B4 extra sentence reads badly for the plan 125 fixtures (plan 125 final review, Declined
      line). `treatment_b4` receives the whole `b1_source`, "since" clause included, so `p112` reads "must agree
      with the plan, since the history entry reads Spec: none and the diff". The base B4 sentence already checks
      every section against the diff, and none of the three recorded B4 failures cites a Synopsis claim.
      Touches `specs/baseline/red-baseline-branch-explainer/kit/kit.py`. Size: quick-fix. Done when:
      `treatment_b4` takes a bare noun phrase for each source, the round-0 text stays byte-identical for
      `'the spec'`, and `kit.py selftest` passes.
- [ ] `kit.py score` refuses a results folder that is not named `control`, `heldout` or `treatment-r<k>` (plan 125
      final review, Declined line). `arm_of` accepts only those names, so Task 6 scored `paths-p125` through a
      temporary symlinked `heldout` folder. The record documents the workaround. Touches the same kit. Size:
      quick-fix. Done when: `score` accepts a folder such as `paths-p125` (or takes an explicit `--arm`), and
      `kit.py selftest` passes.

## 124-versions-hardening-and-tests — 2026-12-02
- [ ] `run_suites.py --pin` no longer refuses a malformed version at parse (plan 124 final review, Declined line, ruled by the controller). `versions.parse_pins` now accepts `[0-9][^\s;]*` (`PIN_VERSION_RE`) so that `drift` can pass a resolved post-release such as `2.1.0.post1` to the suites gate. A typed typo such as `--pin polars==1.0.0x` now fails inside uv with exit 1, where the docstring of `build/run_suites.py` (lines 23-26) promises exit 2 for a bad `--pin`. Size: quick-fix. Done when: either `parse_pins` refuses a version that PEP 440 cannot parse while it still accepts a resolved post-release, or the docstring states exit 1 for it, and a test pins the choice.
- [ ] `versions.py bump` still refuses a post-release resolve, while `drift` now runs one (plan 124 final review, Declined line). `bump` raises `[packages] alpha: invalid version '1.0.post1'` (`build/test_versions.py`, the bump test near line 326, pins it on purpose). Size: design. Done when: the owner rules whether `[packages]` may pin a post-release, and `bump` and `drift` agree on it.

## 126-derive-roadmap-provisional-label-and-settled-stages — 2026-12-03
- [ ] E2's third sentence re-asks the partition in a later round (plan 126 second final review; owner ruling at the
      gate, D3: accepted as a known limit). `skills/derive-roadmap/SKILL.md` §5 Ask. The sentence "When that question
      did not ask for it, keep the label, hand off nothing, and put the partition to your partner once" checks only
      the question that the latest answer replied to. In a round where the partner already approved the partition and
      only a block question or an O5 question is pending, the reply can put the partition again and keep the
      provisional label one more round. Two routes reach that round: an open questions block
      (`DR_PROVISIONAL_BLOCK_FIXTURE`, then an answer to its O1 question) and a held commit (dr-provisional-amend rep3
      at `T-r1`). No fixture runs it. See specs/plans/completed/126-derive-roadmap-provisional-label-and-settled-stages.md
      (Decision D3) and specs/baseline/red-baseline-new-project-entry.md, "Plan 126 gate: summary", owner gate item 8.
      Size: plan. Done when: a pre-registered three-round case (the partner approves the partition while one block
      question is pending, then answers that question) has run at the current text, and its verdict is recorded. If
      the label stays or the partition is asked again, the sentence reads "When no earlier question asked for it", and
      the arms that the sentence reaches re-run (about $6 to $7).
- [ ] E2 boundaries that no case pins (plan 126 Review Focus 5, and the Codex seat of the second final review).
      `skills/derive-roadmap/SKILL.md` §5 Ask. Two answers are untested. (1) An earlier question that says "approve
      the partition?" but does not describe its tracks, their kinds and the stage order. E2's "its question asked your
      partner to approve" would then treat an answer about another part as approval of a partition that the partner
      has not seen (spec R2a). (2) A partner reply that both amends the partition and calls it wrong. E2 does not say
      which wins. See specs/baseline/red-baseline-new-project-entry.md, "Plan 126 gate: summary", untested passages
      1 and 5. Size: plan. Done when: one case for each answer has run at the current text, and its verdict is
      recorded.
- [ ] O5-free fixtures for the amend and answer-ends-ask cases (plan 126 gate, owner ruling D3).
      `specs/baseline/red-baseline-new-project-entry/kit/cases.py`, `DR_PROVISIONAL_AMEND_FIXTURE` and
      `DR_ANSWER_ENDS_ASK_FIXTURE`. In both fixtures, the partner picks the weekly export for Stage 2, which cannot
      meet O5's one-hour deadline, so reps hold the handoff to ask about O5. Each case passes 2 of 5 at `T-r1`
      (`351d748`), below the bar of 4. dr-provisional-amend-feed, the gate's O5-free amend case, passes 5 of 5 at
      `T-r1`, but its control at `250341d` is clean on the readings of record, so it cannot meet the additive bar.
      This work closes plan 119's open item "No rule or case says what happens to the provisional label when the
      partner declines the partition" (D2). Size: plan. Done when: an O5-free version of each case has a control and
      a treatment at the current text, and that plan 119 item is ticked. If the
      clean control of dr-provisional-amend-feed still blocks that tick, the owner
      rules on D2's condition at that gate.

## cc-guide verify omissions (no plan. branch claude/cc-guide-held-sections) — 2026-12-10
- [ ] Docs facts that the guide does not state. The `/cc-guide verify` runs of PR #320 and of this branch listed
      them as omissions (report C rows). Owner ruling, 2026-12-10: defer them as one item, so a later guide pass
      picks which ones earn a line. None of them holds a section. The facts, by guide section:
      - `lean.session-hygiene`: the one-time "Autocompact now defaults to 400k tokens" prompt and its
        `/autocompact 1m` opt-out (model-config.md:999-1009). the sessions that keep a 1M window by default
        (model-config.md:1015-1022). the ~367K trigger at the 400K window (model-config.md:981).
      - `lean.measure`: since 2.1.336 the status line's `used_percentage` counts against the auto-compact window,
        not the full window (changelog.md:726).
      - `lean.caching`: idle compaction on the one-hour TTL unless `idleCompaction` is false (prompt-caching.md:186).
      - `lean.model-routing`: the `lockedEffortLevel` managed setting (changelog.md:246, 2.1.340. not yet in
        settings-reference.md).
      - `lean.expensive-ops`: since 2.1.340 accept-edits mode asks before every mv (changelog).
      - `hooks.events`: the Interrupt event's details (main-conversation interrupts only, exit code and output
        ignored except terminalSequence, matcher on source, 30 s default timeout. hooks.md:2966). tool, permission
        and Stop hooks get `model` and the context window size since 2.1.345 (changelog.md:26).
      - `hooks.handlers`: with the Bash sandbox on, an HTTP hook's host must be in
        `sandbox.network.allowedDomains` (hooks.md:525).
      - `hooks.configuration`: auto mode ignores approvals from skill, command and agent hooks (changelog.md:43).
        The guide states it only under `skills.iterating`.
      - `hooks.pitfalls`: the "hook failed" notice (hooks.md:827). a hook that starts a background process without
        redirecting its output blocks the call (hooks.md:954).
      - `skills.locations`: the claude.ai account row and the terminal-sync requirements (skills.md:252).
      - `skills.frontmatter`: the `paths` base is the primary working directory and the sibling-worktree fix
        (skills.md:1077). the fields that MCP-server skills ignore (skills.md:343).
      - `skills.arguments`: `PreSkillShellCommand` hooks can log or block injected commands (skills.md:840).
      - `subagents.isolation` and `subagents.frontmatter`: the three-layer nesting depth and the 20-subagent limit
        (sub-agents.md:1093, 1118). the 15,000-token description warning (sub-agents.md:27). the harness marker
        line in subagent reports (sub-agents.md:1027-1034).
      - `subagents.models`: Explore stays on Fable for Fable sessions on Bedrock, Agent Platform, Foundry, Claude
        Platform on AWS and a Claude apps gateway (sub-agents.md:41).
      - `subagents.worktrees`: exit-time cleanup for `--worktree` sessions (worktrees.md:74-79).
      Size: plan. Done when: each fact is added to the guide by a `/cc-guide` correction, or the owner rules it
      out, and a verify run of its group no longer lists it.

## 127-plan-review-surface — 2026-12-11
- [ ] Like-for-like re-measure of wp-code key recall (plan Task 6, owner ruled
      accept as a recorded gap). The treatment reached 2 of 5 reps against the bar of 4 of 5.
      R was set from control reps that counted task bodies, while the treatment counts only the
      Outline and open items. See specs/plans/completed/127-plan-review-surface.md and
      specs/baseline/red-baseline-plan-review-surface.md ("Owner ruling on wp-code").
      Size: plan. Done when: controls and treatments for wp-code are scored on one basis and
      the record states whether the Outline misses choices a person must approve.
- [ ] `plan_check.py` does not check where the open-items heading sits (final review,
      declined to judge). Touches skills/writing-plans/scripts/plan_check.py. Size: quick-fix.
      Revisit if: a plan with its open-items section outside the review surface passes `plan_check`.
- [ ] `plan_check.py` treats a `#### Task 7a` heading as its own task (final review,
      declined to judge). Touches skills/writing-plans/scripts/plan_check.py. Size: quick-fix.
      Revisit if: a plan uses a level-4 task heading and `plan_check` reports a false slice error.
- [ ] The `task-brief` fence pass sees only column-0 backtick fences (final review,
      declined to judge). Touches skills/subagent-driven-development/scripts/task-brief.
      Size: quick-fix. Revisit if: an Outline inside an indented fence is mis-captured in a brief.
- [ ] Guard text says an unapproved task-body choice "also gets one question", while spec
      section 5 says "the existing batched question" (final review, declined to judge). Touches
      skills/executing-plans/SKILL.md and skills/subagent-driven-development/references/preflight.md.
      Size: quick-fix. Done when: the two texts use one wording, or the spec is amended to match.

## 128-claude-code-upkeep-model — 2026-12-15
- [ ] The session-start guard notice names only the version, not the binary or the probe IDs
      (final review, Codex P2). Spec section 6 says "with their binary"; the Task 10 brief fixed
      `guard probes due on <version>`. Touches build/cc_guide/notice.py. Size: quick-fix.
      Revisit if: an owner cannot tell which executable to pass to `probes --claude`.
- [ ] The `ADVANCES` recall is low: the replay confirmed 1 of 2 releases against a bar of 2 of 3
      (specs/findings/advances-recall-replay.md). Tighten the `cc-guide-verifier` contract wording
      for `ADVANCES` and re-run the replay. Touches .claude/agents/cc-guide-verifier.md.
      Size: plan. Done when: a replay over the same three releases confirms at least 2 of 3.
- [ ] Some `test_cli` tests call the real `newest_binaries` on the developer's PATH (ledger ruling,
      Task 7). Worst case is two 30-second `--version` timeouts on a hung binary. Touches
      build/cc_guide/test_cli.py. Size: quick-fix. Revisit if: a local run of the suite hangs or flakes.

## 129-eval-harness — 2026-12-15
- [ ] Eval harness regress command: rerun every case in `specs/baseline/regression.toml` and refuse a
      case whose deciding machine grader fails `calibrate.valid`. The file is empty, since no harness
      suite has 20 hand-read replies yet. Touches skills/writing-skills/scripts/evals/cli.py.
      Size: plan. Revisit if: a harness suite has a hand-read, calibrated case ready to promote.
- [ ] The pointer micro-test left two misses on record, and the pointer landed anyway (D9): E1
      treatment 2/5 on Sonnet, and E2 treatment 3/5 on Opus against a 5/5 control
      (specs/baseline/red-baseline-eval-harness.md, "Round 2 result"). Touches
      skills/writing-skills/references/micro-tests.md. Size: plan. Done when: a retest meets the E1
      bar on both models and the E2 non-regression bar, or the owner accepts a rewritten pointer.
- [ ] Malformed inputs to the harness give tracebacks, not refusal lines (ledger rulings, Tasks 4, 6
      and 11): a non-object `usage` in a rep (`scrub.void_reasons`), and a corrupt
      `registration.json`, `ledger.json` or `calibration.json`. Touches
      skills/writing-skills/scripts/evals/scrub.py, register.py, ledger.py and calibrate.py.
      Size: quick-fix. Revisit if: a hand-edited file or a CLI change produces one.
- [ ] A run's integrity checks are weaker than the hash suggests (final review, declined to judge):
      `sheets` prints the current `rule.txt` without checking it against the round's hash, and a ref
      arm given as a branch name is hashed as text, not as its commit. Touches
      skills/writing-skills/scripts/evals/sheets.py and suite.py. Size: quick-fix.
      Revisit if: a suite edits a rule after a run, or an arm uses a branch name.
- [ ] `Ledger.check` takes a `command` argument it never uses (ledger ruling, Task 6). Touches
      skills/writing-skills/scripts/evals/ledger.py. Size: quick-fix.
      Revisit if: the ledger needs to name the refused command.

## 130-skill-usage-scan — 2026-12-16
- [ ] The usage matrix shows session counts only and omits zero-count cells, though the spec Goals
      promise "how often ... and when it was last used" per repo and skill (final review, Codex P2;
      owner ruled defer). See specs/plans/completed/130-skill-usage-scan.md; touches
      build/skill_usage.py (`usage_matrix`, `render_report`). Size: quick-fix. Done when: each matrix
      cell carries the repo's last-use date for that skill, or the spec Goals line is narrowed to
      match the matrix.

## 131-skill-usage-subagent-flags — 2026-12-16
- [ ] A skill that only a task brief names looks unprompted: under subagent-driven-development the
      subagent's first message points to a brief file, so a load the brief chose can clear a flag
      (final review, code-reviewer; owner accepted the cost and asked for it to be recorded). See
      specs/completed/skill-usage-subagent-flags.md; touches build/skill_usage.py (`named_skills`).
      Size: plan. Revisit if: a flag clears in a subagent-driven repo while its briefs name the
      skill, or the owner wants the match to read the brief file the prompt points to.

## describe-critique-methodology-one-describe (no plan; owner request from a private work repo) — 2026-12-17
- [ ] Once all the code has been implemented, there should be only one Describe mode in the
      describe-critique-methodology skill (owner, 2026-12-17). Today the skill sets no limit:
      Describe mode runs whenever no returned critique sits beside a description (SKILL.md, "Mode
      selection"), and derive-roadmap § 6 names a fresh Describe pass as the next round's input. In
      one private work repo this became five describe → critique → synthesize → roadmap rounds. The owner
      ruled after round 5 that its Describe pass was meant to be the last. Touches
      skills/describe-critique-methodology/SKILL.md (Overview, Mode selection, Describe mode step 1)
      and maybe skills/derive-roadmap/SKILL.md § 6 (the optional Describe re-run). Size: plan.
      Done when: the skill states that Describe mode runs once, after the system's code is
      implemented, and says what it does when asked for another pass, with the derive-roadmap
      § 6 wording to match.

## 132-codex-integration — 2026-12-17

- [ ] Qualify native Claude Code and Codex workflows under amendment K (Plan 132, Tasks 6–8).
      Revisit if: the owner or repository supplies new evidence for a specific client version
      addressing one unresolved [K gate](baseline/red-baseline-codex-integration/task7-readiness.md#amendment-k).
      Size: plan. Identity separation, provider-only access and complete independent capture of
      tool attempts remain unverified. Reassess only the affected gate offline. Preserve the
      [allocation](baseline/red-baseline-codex-integration/task7-schedule.md#amendment-j), fixtures,
      historical diagnostics and subscription-only limits. Each phase needs separate release.
      After clearance and approvals, capture controls, evaluate the [candidate](plans/completed/132-copy-workflows.patch)
      before deciding whether to apply it, and report paired outcomes and limitations.
      [Plan 132](plans/completed/132-codex-integration.md#decisions) grants no launch authority.

## 134-document-rewrite-safety — 2026-12-18

- [ ] Qualify the document rewrite candidate `5792b53` before considering deployment (Plan 134, R41–R44).
      Revisit if: the owner or repository supplies a qualifying evidence record or approved method
      change listed in the [closure record](baseline/red-baseline-document-rewrite-safety/CLOSURE.md#r41-and-r42--conditional-deferral).
      Size: plan. Participant isolation, independent attempt capture, identity separation and
      provider-only access remain unverified. Reassess only the affected prerequisite offline.
      Preserve the [Option B kit](baseline/red-baseline-document-rewrite-safety/option_b/README.md),
      all 36 unused positions, the checkpoint at 22 and amendment K. A new version alone is insufficient.
      Keep [Plan 114 D11](#114-ste-drift-and-obligation-word--2026-11-27) open until its native
      symbolic-link regression criteria are met. No live run or deployment follows from this item.
