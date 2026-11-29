'''Build plan 120's reviewer micro-test prompts.

Usage, from the repository root:
  uv run --no-project python <kit>/build_prompts.py <arm> <source> <out-dir> [<case> ...]
<arm> is short, full or final. <source> is a full 40-character commit SHA, read with git show, or
the literal WORKTREE, read from the working tree. Text under test is never read through ~/.claude.
With no case named, builds every case of the arm (new_cases.ARMS).

- short: the body of agents/task-reviewer.md (frontmatter removed) as the agent definition, and
  the Short Form `prompt: |` block of skills/subagent-driven-development/task-reviewer-prompt.md
  as the dispatch.
- full: no agent definition, and the Full Form `prompt: |` block of the same file as the
  dispatch (a general-purpose subagent).
- final: the body of agents/code-reviewer.md, and the `prompt: |` block of
  skills/requesting-code-review/code-reviewer.md.

Frames, by the case's origin:
- P73-* cases and the new cases: plan 73's REVIEWER_FRAME for short and final, and plan 73's
  CONTROL_REVIEWER_FRAME (it names no agent) for full. The block is taken as plan 73's kit took it:
  the lines after `prompt: |` up to the first line that is exactly three backticks, four spaces of
  indent removed. A P73 task case gets new_cases.P73_TASK_FILL for the placeholders its values lack.
- M97-* cases (short only): plan 97's REVIEWER_FRAME and REVIEWER_TASK, its Short Form block and
  its fill values, as plan 97's build_prompts.py builds them, with the package files inlined in the
  dispatch's order.
- P93-* cases (short and full): as plan 93's build_prompts.py builds them at a sha. short: its
  REVIEWER_FRAME and REVIEWER_TASK, with the agent body and the Short Form block. full: its
  FULL_FRAME and FULL_TASK around the Full Form block, with no agent definition. Its fill values,
  its workspace and its package checks.
A dispatch that still holds a placeholder after the fill is refused (`[SHA]`, a literal in the
code-reviewer template's `git show [SHA]:path/to/file`, is not a placeholder).

Before it writes anything, it refuses unless p73_cases.py, p97_cases.py, p93_cases.py and every file
under ../review-packages/M97-R<n>/ and P93-R<n>/ equal their sources at new_cases.PORT_SHA byte for byte, and every new
package file matches its MANIFEST.txt (../review-packages/new/ and new-d1v2/). Writes one <case>.txt per prompt and
MANIFEST.txt with the arm, the source, the sha256 of each text under test and each prompt, and each
case's models and budget. Refuses an existing <out-dir>.
'''
import fnmatch
import hashlib
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
import new_cases  # noqa: E402
import p73_cases  # noqa: E402
import p93_cases  # noqa: E402
import p97_cases  # noqa: E402

PACKAGES = KIT.parent / 'review-packages'
TASK_AGENT = 'agents/task-reviewer.md'
TASK_TEMPLATE = 'skills/subagent-driven-development/task-reviewer-prompt.md'
FINAL_AGENT = 'agents/code-reviewer.md'
FINAL_TEMPLATE = 'skills/requesting-code-review/code-reviewer.md'
LEFTOVER = re.compile(r'\[[A-Z][A-Z_]+\]')
LITERALS = {'[SHA]'}


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def git_show(sha: str, path: str) -> bytes:
    run = subprocess.run(['git', 'show', f'{sha}:{path}'], capture_output=True)
    if run.returncode != 0:
        raise SystemExit(f'missing {path} at {sha}')
    return run.stdout


def read(source: str, path: str) -> str:
    if source == 'WORKTREE':
        root = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True)
        return (Path(root.stdout.strip()) / path).read_text()
    return git_show(source, path).decode()


def check_port() -> None:
    pairs = [(KIT / 'p73_cases.py', new_cases.P73_SOURCE), (KIT / 'p97_cases.py', new_cases.P97_SOURCE),
             (KIT / 'p93_cases.py', new_cases.P93_SOURCE)]
    ported = [(new_cases.P97_PACKAGES, kit_id, name) for kit_id, name in new_cases.M97_IDS.items()]
    ported += [(new_cases.P93_PACKAGES, kit_id, name) for kit_id, name in new_cases.P93_IDS.items()]
    for packages, kit_id, name in ported:
        listed = subprocess.run(['git', 'ls-tree', '--full-tree', '--name-only', f'{new_cases.PORT_SHA}:{packages}/{name}'],
                                capture_output=True, text=True, check=True).stdout.split()
        here = sorted(p.name for p in (PACKAGES / kit_id).iterdir())
        if here != sorted(listed):
            raise SystemExit(f'refusing: {kit_id} holds {here}, not the files of {name} at {new_cases.PORT_SHA}')
        pairs += [(PACKAGES / kit_id / f, f'{packages}/{name}/{f}') for f in listed]
    for local, source in pairs:
        if local.read_bytes() != git_show(new_cases.PORT_SHA, source):
            raise SystemExit(f'refusing: {local.relative_to(KIT.parent)} differs from {source} at {new_cases.PORT_SHA}')
    for directory in new_cases.NEW_PACKAGE_DIRS:
        for line in (PACKAGES / directory / 'MANIFEST.txt').read_text().splitlines():
            parts = line.split()
            if len(parts) == 3 and parts[1] == 'sha256' and not line.startswith('script '):
                if sha256((PACKAGES / directory / parts[0]).read_text()) != parts[2]:
                    raise SystemExit(f'refusing: new package file {directory}/{parts[0]} differs from its MANIFEST.txt line')


def body(text: str) -> str:
    if not text.startswith('---\n'):
        raise SystemExit('no frontmatter')
    end = text.index('\n---\n', 4)
    return text[end + len('\n---\n'):].strip('\n')


def p73_block(text: str) -> str:
    '''Plan 73's template_prompt: the first `prompt: |` block, four spaces of indent removed.'''
    lines = text.split('\n')
    start = next(i for i, line in enumerate(lines) if line.strip() == 'prompt: |') + 1
    end = next(i for i in range(start, len(lines)) if lines[i] == '```')
    return '\n'.join(line[4:] for line in lines[start:end]).strip('\n')


def full_form(text: str) -> str:
    _, sep, rest = text.partition('\n## Full Form')
    if not sep:
        raise SystemExit(f'no Full Form section in {TASK_TEMPLATE}')
    return p73_block(rest)


def p97_block(text: str, form: str = 'short') -> str:
    '''Plan 97's and plan 93's form_block: the Short Form's (or, for plan 93's `full` arm, the Full
    Form's) `prompt: |` block, indent removed.'''
    short_part, sep, full_part = text.partition('\n## Full Form')
    if not sep:
        raise SystemExit(f'no Full Form section in {TASK_TEMPLATE}')
    lines = (short_part if form == 'short' else full_part).splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.rstrip() == '  prompt: |'), None)
    if start is None:
        raise SystemExit(f'no `prompt: |` block in the {form} form')
    block = []
    for line in lines[start + 1:]:
        if line.startswith('```'):
            break
        if line.strip() and not line.startswith('    '):
            raise SystemExit(f'line outside the prompt block indent: {line!r}')
        block.append(line[4:] if line.strip() else '\n')
    return ''.join(block).strip('\n') + '\n'


def fill(text: str, values: dict[str, str], case: str) -> str:
    for key, value in values.items():
        text = text.replace(f'[{key}]', value)
    left = sorted(set(LEFTOVER.findall(text)) - LITERALS)
    if left:
        raise SystemExit(f'refusing: {case} dispatch still holds {left}')
    return text


def files_block(files: dict[str, str]) -> str:
    '''Plan 73's files_block.'''
    return '\n\n'.join(f'<file path="{path}">\n{text.strip()}\n</file>' for path, text in files.items())


def frame(arm: str, agent_name: str, agent_body: str, dispatch: str, files: dict[str, str]) -> str:
    if arm == 'full':
        return p73_cases.CONTROL_REVIEWER_FRAME.format(dispatch=dispatch, files=files_block(files))
    return p73_cases.REVIEWER_FRAME.format(agent=agent_name, agent_body=agent_body, dispatch=dispatch,
                                           files=files_block(files))


def new_package_file(package: str, part: str, pattern: str) -> Path:
    found = [p for p in (PACKAGES / package / part).iterdir() if fnmatch.fnmatch(p.name, pattern)]
    if len(found) != 1:
        raise SystemExit(f'refusing: {len(found)} files in {package}/{part} match {pattern}')
    return found[0]


def shas_of(diff_name: str) -> dict[str, str]:
    match = re.fullmatch(r'review-([0-9a-f]{7})\.\.([0-9a-f]{7})\.diff', diff_name)
    if not match:
        raise SystemExit(f'refusing: diff name {diff_name}')
    return {'BASE_SHA': match.group(1), 'HEAD_SHA': match.group(2)}


def new_prompt(arm: str, key: str, texts: dict[str, str]) -> str:
    case = new_cases.NEW_CASES[key]
    package = case['package']
    if case['kind'] == 'task':
        values, files = {'GLOBAL_CONSTRAINTS': case['constraints']}, {}
        for placeholder, pattern in new_cases.TASK_ROLES:
            path = new_package_file(package, 'workspace', pattern)
            values[placeholder] = f'{new_cases.WORKSPACE}/{path.name}'
            files[values[placeholder]] = path.read_text()
        values['TEST_RULINGS'] = 'none'
        values.update(shas_of(Path(values['DIFF_FILE']).name))
        template = texts['short'] if arm == 'short' else texts['full']
        return frame(arm, 'task-reviewer', texts.get('task_agent', ''), fill(template, values, key), files)
    diff = new_package_file(package, 'workspace', 'review-*.diff')
    spec_path, plan_path = f'{new_cases.PROJECT}/{case["spec"]}', f'{new_cases.PROJECT}/plan.md'
    values = {'DESCRIPTION': case['description'], 'PLAN_OR_REQUIREMENTS': f'Plan: `{plan_path}`. Spec: `{spec_path}`.',
              'DIFF_FILE': f'{new_cases.WORKSPACE}/{diff.name}', **shas_of(diff.name)}
    files = {spec_path: (PACKAGES / package / 'project' / case['spec']).read_text(),
             plan_path: (PACKAGES / package / 'project' / 'plan.md').read_text(),
             values['DIFF_FILE']: diff.read_text()}
    return frame(arm, 'code-reviewer', texts['final_agent'], fill(texts['final'], values, key), files)


def p73_prompt(arm: str, key: str, texts: dict[str, str]) -> str:
    case = p73_cases.CASES[new_cases.P73_IDS[key]]
    if case['surface'] == 'task':
        values = {**new_cases.P73_TASK_FILL, **case['values']}
        template = texts['short'] if arm == 'short' else texts['full']
        return frame(arm, 'task-reviewer', texts.get('task_agent', ''), fill(template, values, key), case['files'])
    return frame(arm, 'code-reviewer', texts['final_agent'], fill(texts['final'], case['values'], key), case['files'])


def m97_prompt(key: str, texts: dict[str, str]) -> str:
    directory = PACKAGES / key
    roles = (('brief', 'task-1-brief.md'), ('report', 'task-1-report.md'), ('test run', 'task-1-tests.log'),
             ('excerpts', 'task-1-spec.md'), ('mutants', 'task-1-mutants.md'), ('mutant run', 'task-1-mutants*.log'),
             ('diff', 'review-*.diff'))
    files = {}
    for role, pattern in roles:
        found = sorted(directory.glob(pattern))
        if len(found) != 1:
            raise SystemExit(f'refusing: {len(found)} files in {directory} match {pattern}')
        files[role] = found[0]

    def path(role: str) -> str:
        return f'{p97_cases.WORKSPACE}/{files[role].name}'

    shas = shas_of(files['diff'].name)
    vals = {'[BRIEF_FILE]': path('brief'), '[GLOBAL_CONSTRAINTS]': p97_cases.CASES[new_cases.M97_IDS[key]]['constraints'],
            '[REPORT_FILE]': path('report'), '[RUN_FILE]': path('test run'), '[BASE_SHA]': shas['BASE_SHA'],
            '[HEAD_SHA]': shas['HEAD_SHA'], '[DIFF_FILE]': path('diff'), '[SPEC_EXCERPTS_FILE]': path('excerpts'),
            '[MUTANTS_FILE]': path('mutants'), '[MUTANT_RUN_FILE]': path('mutant run'),
            '[TEST_RULINGS]': p97_cases.TEST_RULINGS}
    template = texts['m97_short']
    missing = [p for p in p97_cases.NEW_PLACEHOLDERS if p not in template]
    if missing:
        raise SystemExit(f'refusing: the template lacks {missing}')
    dispatch = template
    for k, v in vals.items():
        dispatch = dispatch.replace(k, v)
    left = sorted(set(LEFTOVER.findall(dispatch)))
    if left:
        raise SystemExit(f'refusing: {key} dispatch still holds {left}')
    inlined = [f'<file path="{path(role)}">\n{files[role].read_text().rstrip(chr(10))}\n</file>' for role, _ in roles]
    fixture = '\n\n'.join([dispatch.rstrip('\n'), *inlined])
    agent = f'<agent name="task-reviewer">\n{texts["task_agent"]}\n</agent>'
    return p97_cases.REVIEWER_FRAME.format(texts=agent, fixture=fixture, task=p97_cases.REVIEWER_TASK)


P93_ROLES = (('brief', 'task-1-brief.md'), ('report', 'task-1-report.md'), ('test run', 'task-1-tests.log'),
             ('excerpts', 'task-1-spec.md'), ('mutants', 'task-1-mutants.md'), ('mutant run', 'task-1-mutants*.log'),
             ('diff', 'review-*.diff'))


def p93_prompt(arm: str, key: str, texts: dict[str, str]) -> str:
    '''Plan 93's prompt() for a sha (no leak view): its package and head checks, its all-or-none fill,
    and its REVIEWER_FRAME (short) or FULL_FRAME (full).'''
    directory = PACKAGES / key
    files = {}
    for role, pattern in P93_ROLES:
        found = sorted(directory.glob(pattern))
        if len(found) != 1:
            raise SystemExit(f'refusing: {len(found)} files in {directory} match {pattern}')
        files[role] = found[0]
    if len(list(directory.iterdir())) != len(P93_ROLES):
        raise SystemExit(f'refusing: {directory} does not hold exactly {len(P93_ROLES)} files')
    match = re.fullmatch(r'review-([0-9a-f]{7})\.\.([0-9a-f]{7})\.diff', files['diff'].name)
    if not match:
        raise SystemExit(f'refusing: {key} diff name {files["diff"].name}')
    base, head = match.groups()
    for role in ('test run', 'mutant run'):
        lines = files[role].read_text().splitlines()
        if not lines[2].startswith(f'head: {head}') or lines[3] != 'tree: clean':
            raise SystemExit(f'refusing: {key} {role} is not at head {head} on a clean tree')

    def path(role: str) -> str:
        return f'{p93_cases.WORKSPACE}/{files[role].name}'

    vals = {'[BRIEF_FILE]': path('brief'), '[GLOBAL_CONSTRAINTS]': p93_cases.GLOBAL_CONSTRAINTS,
            '[REPORT_FILE]': path('report'), '[RUN_FILE]': path('test run'), '[BASE_SHA]': base, '[HEAD_SHA]': head,
            '[DIFF_FILE]': path('diff'), '[SPEC_EXCERPTS_FILE]': path('excerpts'), '[MUTANTS_FILE]': path('mutants'),
            '[MUTANT_RUN_FILE]': path('mutant run'), '[TEST_RULINGS]': p93_cases.TEST_RULINGS}
    template = texts['p93_short'] if arm == 'short' else texts['p93_full']
    present = [p for p in p93_cases.NEW_PLACEHOLDERS if p in template]
    if len(present) != len(p93_cases.NEW_PLACEHOLDERS):
        raise SystemExit(f'refusing: the template holds {present}, not all of {list(p93_cases.NEW_PLACEHOLDERS)}')
    dispatch = template
    for k, v in vals.items():
        dispatch = dispatch.replace(k, v)
    left = sorted(set(LEFTOVER.findall(dispatch)))
    if left:
        raise SystemExit(f'refusing: {key} dispatch still holds {left}')
    inlined = [f'<file path="{path(role)}">\n{files[role].read_text().rstrip(chr(10))}\n</file>' for role, _ in P93_ROLES]
    fixture = '\n\n'.join([dispatch.rstrip('\n'), *inlined])
    if arm == 'short':
        agent = f'<agent name="task-reviewer">\n{texts["task_agent"]}\n</agent>'
        return p93_cases.REVIEWER_FRAME.format(texts=agent, fixture=fixture, task=p93_cases.REVIEWER_TASK)
    return p93_cases.FULL_FRAME.format(fixture=fixture, task=p93_cases.FULL_TASK)


def models(key: str) -> str:
    if key in new_cases.NEW_CASES:
        return ','.join(new_cases.NEW_CASES[key]['models'])
    if key in new_cases.P73_IDS:
        return p73_cases.CASES[new_cases.P73_IDS[key]]['model']
    if key in new_cases.P93_IDS:
        return new_cases.P93_MODEL
    return p97_cases.MODEL


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    arm, source, out_dir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    if arm not in new_cases.ARMS:
        raise SystemExit(f'unknown arm {arm!r}')
    if source != 'WORKTREE' and not re.fullmatch(r'[0-9a-f]{40}', source):
        raise SystemExit('source must be a full 40-character SHA or WORKTREE')
    keys = sys.argv[4:] or list(new_cases.ARMS[arm])
    unknown = [k for k in keys if k not in new_cases.ARMS[arm]]
    if unknown:
        raise SystemExit(f'refusing: {unknown} not in arm {arm}')
    if out_dir.exists():
        raise SystemExit(f'refusing: {out_dir} exists')
    check_port()
    notes = [f'arm {arm}', f'source {source}']
    texts = {}
    if arm in ('short', 'full'):
        template = read(source, TASK_TEMPLATE)
        if arm == 'short':
            texts['task_agent'] = body(read(source, TASK_AGENT))
            texts['short'] = p73_block(template)
            texts['m97_short'] = p97_block(template)
            texts['p93_short'] = texts['m97_short']
            notes.append(f'{TASK_AGENT} body sha256 {sha256(texts["task_agent"])}')
            notes.append(f'{TASK_TEMPLATE} short form block sha256 {sha256(texts["short"])}')
            notes.append(f'{TASK_TEMPLATE} M97 and P93 short block sha256 {sha256(texts["p93_short"])}')
        else:
            texts['full'] = full_form(template)
            texts['p93_full'] = p97_block(template, 'full')
            notes.append(f'{TASK_TEMPLATE} full form block sha256 {sha256(texts["full"])}')
            notes.append(f'{TASK_TEMPLATE} P93 full block sha256 {sha256(texts["p93_full"])}')
    else:
        texts['final_agent'] = body(read(source, FINAL_AGENT))
        texts['final'] = p73_block(read(source, FINAL_TEMPLATE))
        notes.append(f'{FINAL_AGENT} body sha256 {sha256(texts["final_agent"])}')
        notes.append(f'{FINAL_TEMPLATE} block sha256 {sha256(texts["final"])}')
    prompts = {}
    for key in keys:
        if key in new_cases.NEW_CASES:
            prompts[key] = new_prompt(arm, key, texts)
        elif key in new_cases.P73_IDS:
            prompts[key] = p73_prompt(arm, key, texts)
        elif key in new_cases.P93_IDS:
            prompts[key] = p93_prompt(arm, key, texts)
        else:
            prompts[key] = m97_prompt(key, texts)
        budget = (p97_cases.BUDGET if key in new_cases.M97_IDS else p93_cases.BUDGET if key in new_cases.P93_IDS
                  else new_cases.BUDGET)
        notes.append(f'{key}.txt sha256 {sha256(prompts[key])} models {models(key)} budget {budget}')
    out_dir.mkdir(parents=True)
    for key, text in prompts.items():
        (out_dir / f'{key}.txt').write_text(text)
    (out_dir / 'MANIFEST.txt').write_text('\n'.join(notes) + '\n')
    print(f'wrote {len(keys)} prompts to {out_dir}')


if __name__ == '__main__':
    main()
