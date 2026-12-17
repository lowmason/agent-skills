# Codex repository instructions

Read [`CLAUDE.md`](CLAUDE.md) completely before changing this repository. It is
the canonical maintainer guide despite its legacy runtime-specific filename;
its provenance, testing, skill-authoring, and spec-lifecycle requirements apply
equally when working in Codex.

Runtime adapters under `runtimes/` are generated artifacts. Edit the canonical
definitions in `agents/` or `commands/`, then run:

```bash
uv run --with pyyaml python build/sync_runtime_assets.py
```

Never hand-edit generated adapter files. Verify them with the same command plus
`--check`.

For Codex integration changes and version-sensitive answers, use the
openai-docs skill when available. Otherwise consult the [official manual](https://developers.openai.com/codex/codex-manual.md)
and its relevant topic pages directly. Use the [local guide](specs/guides/codex-customization-guide.md)
for repository decisions. Record source, review date, client, known version
and whether each consequential claim is documented or observed. If they
differ, report both and honor the observed limit on that installation.
Offline, keep prior evidence and mark verification pending. Recheck affected
claims and probes before advancing the guide stamp. A version alone cannot
justify a change. Keep installs, ordinary skill use and commit checks offline.
