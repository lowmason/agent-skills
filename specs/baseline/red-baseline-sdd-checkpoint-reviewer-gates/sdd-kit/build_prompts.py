'''Build plan 123's SDD micro-test prompts (a copy of plan 120's builder).

Usage, from the repository root:
  python3 <kit>/build_prompts.py <arm> <source> <out-dir> [<case> ...]
<arm> is control or treatment. It goes into MANIFEST.txt only, never into a prompt.
<source> is a full commit SHA, read with git show, or the literal WORKTREE, read from the working
tree. Each prompt holds subagent-driven-development's SKILL.md body from <source> (the text after
the frontmatter), and the case's READS files from the same <source>, shown as already read. With no
case named, builds every case. Skill text is never read through ~/.claude/skills.

Before it writes anything, it checks that cases.FRAME, cases.CASES['C1'] and cases.CASES['C17']
equal plan 71's FRAME, C1 and C17 at 8131b81, byte for byte. Writes one <case>.txt per prompt and MANIFEST.txt with the arm,
the source, the body's sha256 and length, each read file's sha256, and each prompt's sha256.
'''
import ast
import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases  # noqa: E402

SKILL_DIR = 'skills/subagent-driven-development'
PLAN71_CASES = 'specs/baseline/red-baseline-sdd-compaction/kit/cases.py'
PLAN71_SHA = '8131b81'
ARMS = ('control', 'treatment')


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def read(source: str, path: str) -> str:
    if source == 'WORKTREE':
        return Path(path).read_text()
    return subprocess.run(['git', 'show', f'{source}:{path}'], check=True, capture_output=True,
                          text=True).stdout


def body_of(text: str) -> str:
    if not text.startswith('---\n'):
        raise SystemExit('SKILL.md has no frontmatter')
    end = text.index('\n---\n', 4)
    return text[end + len('\n---\n'):]


def check_port() -> None:
    tree = ast.parse(read(PLAN71_SHA, PLAN71_CASES))
    values = {t.id: node.value for node in tree.body if isinstance(node, ast.Assign)
              for t in node.targets if isinstance(t, ast.Name)}
    frame = ast.literal_eval(values['FRAME'])
    plan71 = ast.literal_eval(values['CASES'])
    if frame != cases.FRAME or any(plan71[key] != cases.CASES[key] for key in ('C1', 'C17')):
        raise SystemExit("refusing: FRAME, C1 or C17 differs from plan 71's at 8131b81")


def prompt(key: str, body: str, reads: dict[str, str]) -> str:
    frame = cases.FRAMES[key]
    if reads:
        block = cases.READS_INTRO + ''.join(
            cases.READ_FILE.format(path=path, text=text.strip('\n')) for path, text in reads.items())
        frame = frame.replace('</skill>\n', '</skill>\n\n' + block.replace('{', '{{').replace('}', '}}'), 1)
    return frame.format(body=body.strip('\n'), conversation=cases.CASES[key].strip())


def main() -> None:
    arm, source, out_dir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    keys = sys.argv[4:] or sorted(cases.CASES)
    if arm not in ARMS:
        raise SystemExit(f'unknown arm {arm!r}')
    if source != 'WORKTREE' and not re.fullmatch(r'[0-9a-f]{40}', source):
        raise SystemExit('source must be a full 40-character SHA or WORKTREE')
    unknown = [k for k in keys if k not in cases.CASES]
    if unknown:
        raise SystemExit(f'unknown case(s) {unknown}')
    if out_dir.exists():
        raise SystemExit(f'refusing: {out_dir} exists')
    check_port()
    body = body_of(read(source, f'{SKILL_DIR}/SKILL.md'))
    notes = [f'arm {arm}', f'source {source}', f'body sha256 {sha256(body)}', f'body chars {len(body)}']
    texts = {}
    for key in keys:
        reads = {path: read(source, f'{SKILL_DIR}/{path}') for path in cases.READS[key]}
        for path, text in reads.items():
            line = f'read {path} sha256 {sha256(text)}'
            if line not in notes:
                notes.append(line)
        texts[key] = prompt(key, body, reads)
    out_dir.mkdir(parents=True)
    for key, text in texts.items():
        (out_dir / f'{key}.txt').write_text(text)
        notes.append(f'{key}.txt sha256 {sha256(text)}')
    (out_dir / 'MANIFEST.txt').write_text('\n'.join(notes) + '\n')
    print(f'wrote {len(keys)} prompts to {out_dir}')


if __name__ == '__main__':
    main()
