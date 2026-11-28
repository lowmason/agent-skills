# Skill-scanner run, 2026-11

**Status:** findings record for plan 118, Task 10. It triages the first run of
`build/skill_scan.sh` on `skills/`.

## The run

- Scanner: Cisco `skill-scanner` 2.3.2 (`skill-scanner --version` prints `skill-scanner 2.3.2`).
- Command: `bash build/skill_scan.sh --format json --output <scratch>/scan.json`, then
  `bash build/skill_scan.sh --format summary`. The wrapper adds `scan-all skills --recursive
  --policy balanced --fail-on-severity high`. It runs the static analyzers only, so no skill text
  left the machine. The JSON stays in a local scratch folder and is not committed.
- Date: 2026-11-28, on branch `claude/execute-plan-118-84c006` at `c14cb45`.
- Exit code: 1 for both runs. `--fail-on-severity high` fails when a finding is high or critical.
- Skills scanned: 39. Skills with no high or critical finding: 37.

| Severity | First run | After the fix below |
|---|---|---|
| Critical | 1 | 1 |
| High | 1 | 1 |
| Medium | 59 | 57 |
| Low | 33 | 33 |
| Info | 24 | 24 |
| Total | 118 | 116 |

The scanner reads the working tree, not git. Seven low findings come from gitignored
`.pytest_cache/` folders, which a CI checkout does not have. Every other finding comes from a
tracked file, or from a member of a tracked `.xlsx` or `.zip` file, which the scanner opens and
counts as files. So those findings recur in the advisory workflow.

## Verdicts

- `true positive`: the finding is right, and the repo should change.
- `accepted`: the finding is right about what the file does, and the repo keeps it on purpose.
- `false positive`: the finding is wrong about what the file does.

"no line" means the scanner gave no line number. Paths are relative to the skill folder.

| # | Skill | File:line | Rule id (plain meaning) | Severity | Verdict | Reason |
|---|---|---|---|---|---|---|
| 1 | brainstorming | `scripts/server.cjs:496` | `COMMAND_INJECTION_JS_CHILD_PROCESS` (the script loads Node's `child_process` module, which runs commands) | critical | accepted | The visual-companion server loads `child_process` only to open the user's browser once. It does so only when `BRAINSTORM_OPEN` is set, only on a loopback bind, and only when no browser is connected. By default it runs the platform launcher (`open`, `rundll32.exe` or the Linux one) with `execFile`, which uses no shell and passes the URL as one argument. Only when the operator sets `BRAINSTORM_OPEN_CMD` does it run that command through a shell, with the URL appended. Each part of the URL is operator-set or local: the display host comes from the operator's `--url-host`, the port is a number, and the key is a generated token. The rule matches the `require` itself, so any use of the module trips it. |
| 2 | geographic-codes | no file, no line | `LOW_ANALYZABILITY` (too much of the skill is in files the scanner cannot read) | high | accepted | The scanner could read 68% of the skill: 9 of 34 files are opaque. All 9 are the tracked `sources/` cache: six `.xls` OMB delineation files, one `.xlsx`, one `.zip` gazetteer, and a printer-settings member of the `.xlsx`. `scripts/build.py --offline` rebuilds `data/` from this cache with no network. The build records each source's URL, sha256 and retrieval time in the data source table. The 34 counts members of the `.xlsx` and the `.zip`. git tracks 21 files in the skill. |
| 3 | classification-codes | no file, no line | `LOW_ANALYZABILITY` | medium | accepted | Same cause as row 2: 26 of 172 files are opaque, so the scanner could read 83%. They are the tracked Census and BLS `.xls` and `.xlsx` files in `sources/`, and their printer-settings members. git tracks 35 files in the skill. The other files the scanner counts are members of the `.xlsx` files. |
| 4 | classification-codes, geographic-codes | `SKILL.md`, no line (one finding each) | `TOOL_ABUSE_UNDECLARED_NETWORK` (the scripts use the network, but the frontmatter does not say so) | medium | true positive, fixed | Both bodies say that the default build downloads from Census and BLS or OMB. But the scanner reads only the `compatibility` field, which said nothing about the network. The fix appends one sentence to each `compatibility` field: rebuilding `data/` with `scripts/build.py` needs network access unless run with `--offline`. Files changed: `skills/classification-codes/SKILL.md` and `skills/geographic-codes/SKILL.md`, one line each. A re-run shows both findings gone (118 to 116 findings, medium 59 to 57). Both skills are the owner's originals, so `NOTICE` needs no line. |
| 5 | classification-codes, geographic-codes | classification-codes `scripts/build.py:119`, `:121`; geographic-codes `scripts/build.py:197`, `:199` | `DATA_EXFIL_NETWORK_REQUESTS` (the code makes outbound HTTP requests, which could send data out) | medium | accepted | These are the pinned downloads of the official Census, BLS and OMB source files. Each request is a GET of a URL the script pins, with a User-Agent header. classification-codes puts `BLS_CONTACT_EMAIL` in the User-Agent of every request when the variable is set, and requires it for `bls.gov`. The scripts send no file content. `--offline` skips the network. |
| 6 | classification-codes, geographic-codes | classification-codes `sources/`: `2010-occ-codes-with-crosswalk-from-2002-2011.xls`, `2012_NAICS_Structure.xls`, `soc_structure_2010.xls`, and nine `.xlsx` files (`2012_to_2017_NAICS`, `2017-industry-code-list-with-crosswalk`, `2017_NAICS_Structure`, `2017_to_2022_NAICS`, `2018-occupation-code-list-and-crosswalk`, `2022-Census-Industry-Code-List-with-Crosswalk`, `2022_NAICS_Structure`, `soc_2010_to_2018_crosswalk`, `soc_structure_2018`) with each one's `xl/printerSettings/printerSettings*.bin` members; geographic-codes `sources/`: `2013_list1.xls`, `2015_list1.xls`, `2017_list1.xls`, `2018-04_list1.xls`, `2018-09_list1_Sep_2018.xls`, `2020_list1_2020.xls`, `2023_list1_2023.xlsx` and its printer-settings member, `2025_Gaz_counties_national.zip`; all no line | `UNANALYZABLE_BINARY` (a file the scanner cannot read) | medium (35: 26 and 9) | accepted | The committed source cache that `--offline` builds from (row 2). The printer-settings members are page-setup data that Excel writes. |
| 7 | classification-codes, geographic-codes | the nine classification-codes `.xlsx` files of row 6; geographic-codes `sources/2023_list1_2023.xlsx` and `sources/2025_Gaz_counties_national.zip`; all no line | `ARCHIVE_FILE_DETECTED` (the skill holds an archive) | medium (11: 9 and 2) | accepted | An `.xlsx` file is a zip archive by format. The `.zip` is the Census gazetteer as Census publishes it. All are the source cache of row 2. |
| 8 | classification-codes | `sources/2022-Census-Industry-Code-List-with-Crosswalk.xlsx`, no line | `OFFICE_DOCUMENT_THREAT` (an Office file has signs of active content) | medium | false positive | The one indicator is "External relationships: 1". It is a cell hyperlink in `xl/worksheets/_rels/sheet1.xml.rels` to `https://www.census.gov/naics/`. The file has no macros and no encryption, the scanner reports. A hyperlink runs nothing. |
| 9 | geographic-codes | `sources/2025_Gaz_counties_national.zip!/2025_Gaz_counties_national.txt`, no line | `FILE_MAGIC_MISMATCH` (the file's content type does not match its extension) | medium | false positive | Census publishes the gazetteer as a pipe-delimited `.txt` file. Its first line is the header `USPS\|GEOID\|GEOIDFQ\|ANSICODE\|NAME\|...`. The content detector calls it CSV. Delimited text in a `.txt` file hides nothing. |
| 10 | llm-wiki | `scripts/test_distill_sessions.py:40` | `SECRET_PASSWORD_VAR` (a variable holds a hard-coded password) | medium | false positive | The string is test input for the redactor: `password = "hunter2..."` in a test that checks that `redact` removes such an assignment. It is no real secret. |
| 11 | writing-plans | `scripts/test_entry_check.py:22` | `DATA_EXFIL_ENV_VARS` (the code copies the whole process environment) | medium | false positive | The test copies `os.environ` to set the git author and committer dates for a `git` subprocess in a temporary repository. The copy goes only to that local child process. |
| 12 | subagent-driven-development | `scripts/test_sdd_scripts.py:870`, `:879` | `GLOB_HIDDEN_FILE_TARGETING` (a glob pattern targets hidden dot files) | medium | false positive | The pattern is `test-run.*`, which matches the workspace's own `test-run.<n>` files. It starts with no dot, so it matches no hidden file. The rule matches any `.*` in a glob. |
| 13 | brainstorming | `scripts/server.cjs:93`, `:130`, `:194`, `:195`, `:368`, `:392`, `:474`, `:579`, `:632`, `:635`, `:647` | `DATA_EXFIL_JS_FS_ACCESS` (Node file access that could feed a data leak) | low (11) | accepted | The server reads its port and token files, its own `frame-template.html` and `helper.js`, and the screen files in its session folder. It writes the events log, the port file, the token file (mode 0600) and `server-info` (mode 0600) in its state folder. It sends these only to the local browser page that holds the key. |
| 14 | classification-codes, geographic-codes | each `.xlsx` file of row 7, member `_rels/.rels`; no line | `HIDDEN_DATA_FILE` (a file whose name starts with a dot) | low (10: 9 and 1) | false positive | `_rels/.rels` is the package-relationships part that every `.xlsx` file holds, by the Office Open XML format. |
| 15 | recommend-visualization, write-with-asd-ste100 | `scripts/.pytest_cache/CACHEDIR.TAG`, `README.md` and `v/cache/nodeids` in each; `v/cache/lastfailed` in write-with-asd-ste100; no line | `HIDDEN_DATA_FILE` | low (7: 3 and 4) | false positive | These are local pytest caches, ignored by `.gitignore` (`.pytest_cache/`). They are not in git, so a CI checkout does not have them. |
| 16 | classification-codes | `.`, no line | `EXCESSIVE_FILE_COUNT` (the skill holds many files) | low | accepted | The 172 counts the members of each `.xlsx` file. git tracks 35 files: `SKILL.md`, `MANIFEST.md`, `LICENSE`, one reference, two scripts, 16 `data/` CSV tables and 13 source files. The data tables are the skill's purpose. |
| 17 | write-with-asd-ste100 | `scripts/ste-lint.py:2842`, `:3134`, `:3137`; `scripts/test_ste_lint.py:115` | `UNDECLARED_NETWORK_DESTINATION` (a script names a network host that the docs do not mention) | low (4) | false positive | The hosts (`x`, `a.b`, `web.archive.org`, `x.io`) are parts of URLs in the linter's test strings. They check how the linter treats a URL in prose. Neither file opens a network connection. `ste-lint.py` is danyuchn's linter, copied unchanged (`NOTICE`), so it stays unedited. |
| 18 | classification-codes, geographic-codes | the files of row 6 except the `.xlsx` and `.zip` files themselves: the `.xls` files and the printer-settings members; no line | `BINARY_FILE_DETECTED` (the skill holds a binary file) | info (24: 17 and 7) | accepted | The source cache of row 2, as in row 6. |

The rows cover all 118 findings of the first run: 1 + 1 + 1 + 2 + 4 + 35 + 11 + 1 + 1 + 1 + 1 + 2 + 11 + 10 + 7 + 1 + 4 + 24.

## The advisory job's threshold

`--fail-on-severity high` fails the advisory workflow `.github/workflows/skill-scan.yml` on two
findings, and this record rules both `accepted` (rows 1 and 2). No high or critical finding is a true
positive. So the job fails on every run until a skill changes. Lowering the threshold to `critical`
still leaves the job failing, on row 1, because that rule matches the `child_process` import
itself. Only removing the browser-open feature from the brainstorming server would clear it.

Owner question: lower the workflow's `--fail-on-severity` to `critical`, or keep a failing advisory job?

Owner ruling (2026-11-28, plan 118 D5): keep `high` and change nothing. The weekly advisory job
keeps failing on the two accepted findings, rows 1 and 2. No baseline or suppression file is deferred.

This task does not change the threshold, and it adds no suppression file.
