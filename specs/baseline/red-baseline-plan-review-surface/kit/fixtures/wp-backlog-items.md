## 66-package-versions — 2026-10-27

- [ ] Re-check the recommend-visualization library claims on the pinned Polars (plan 66, Task 11,
      deferred): the five `Polars 1.42` citations under `skills/recommend-visualization/` were verified
      on 1.42. Re-running them needs real charts in Altair, matplotlib and plotly. Size: plan. Done
      when: each claim is re-run on the pinned versions, the five citations name them, and `HISTORICAL`
      in `build/versions_check.py` has no `Polars 1.42` entry.
- [ ] Fill the test gaps that the plan 66 reviews listed as Minors. `build/test_versions_check.py`:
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
- [ ] Harden `build/versions.py` against the rough edges that the plan 66 reviews found. (a)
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
