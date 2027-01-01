# Rewrite a document

Use this procedure when a request names a file to rewrite.

1. Check the request and the file names. For a skill definition (`SKILL.md`), an agent definition or a command file, stop and hand off to the writing-skills skill. This includes known aliases. If that skill is unavailable, explain why you stopped.
2. Work from the authorized document directory. Use a quoted relative path. Check the link names and the number of hard links first. If a file has several names, confirm from trusted context that it is an ordinary document. Stop if its scope or purpose is uncertain.
3. Choose the destination with the installed helper. Pass values as separate arguments without a shell. For the Bash examples, bind the variables as data through the process environment. Never paste values into shell code or use eval. Stop if safe argument passing is unavailable.

   ```bash
   uv run "${skill_dir:?}/scripts/rewrite_target.py" -- "${path:?}"
   ```

   - Require exit 0 and one complete JSON decision for the requested file. Keep both fingerprints. For `STOP`, a failed command, silence or an unclear result, stop without editing and explain why.
   - `IN_PLACE` selects the requested file. `COPY` selects a new sibling such as `setup.ste.md` for `setup.md`. Confirm permission for the destination. Leave the link and its target unchanged.
4. Read the document. Run the linter on the original and keep its counts.

   ```bash
   python3 "${skill_dir:?}/scripts/ste-lint.py" --json -- "${path:?}"
   ```

5. Prepare the rewrite without editing the file. Rewrite the file section by section, under the meaning rules in SKILL.md. Keep these parts unchanged: the frontmatter, fenced and inline code, URLs and link targets, quoted text and the table structure. Keep the headings too, unless the request asks to change them. The prose inside a table cell may change.
6. Immediately before the first write, repeat the check with the original `fingerprint`.

   ```bash
   uv run "${skill_dir:?}/scripts/rewrite_target.py" --expect "${fingerprint:?}" -- "${path:?}"
   ```

   Require exit 0 and the same complete decision. Otherwise stop. Write only to the confirmed destination. For a copy, use a create-only operation that fails if the name exists. If you cannot do that, stop. Never write through a link.
7. Check the written text. For a copy, also check the original with the first `source_fingerprint` and the original path.

   ```bash
   uv run "${skill_dir:?}/scripts/rewrite_target.py" --verify-copy "${source_fingerprint:?}" -- "${path:?}"
   ```

   Require exit 0 and `{"preserved":true}`. If a write or check fails, stop and report what happened. Leave recovery to the user.
8. Run the linter on the result. Report the path written, audience, rule set, counts before and after and any `Kept as-is:` notes. Never commit.
