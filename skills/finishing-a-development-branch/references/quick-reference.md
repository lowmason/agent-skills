# Quick Reference

| Option | Codex Review | Merge | Push | Keep Worktree | Cleanup Branch |
|--------|--------------|-------|------|---------------|----------------|
| 1. Merge locally | yes | yes | - | - | yes |
| 2. Create PR | yes | - | yes | yes | - |
| 3. Keep as-is | - | - | - | yes | - |
| 4. Discard | - | - | - | - | yes (force) |

Options 1 and 4 delete the branch in a normal repo or once Step 6 removed the worktree, and keep both the worktree and the branch under MADE_BY `launcher` or after a refused removal.
