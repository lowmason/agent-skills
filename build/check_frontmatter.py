#!/usr/bin/env python3
# cc-guide: skills.frontmatter commands.overview subagents.frontmatter subagents.tools subagents.models @2.1.326
'''Frontmatter and bundled-path lint (Gate A pattern) for three kinds of file: skills
(skills/ and .claude/skills/), agents (agents/ and .claude/agents/) and commands
(commands/). skills/ holds the skills that install, so each gets every SKILL.md check
below (the SHIPPED profile). .claude/skills/ holds this repo's own Claude-only skills,
which never install: each gets every check except license and the Codex parity rule
(the PROJECT_LOCAL profile). runtimes/codex/skills/ holds the generated Codex
command skills: each gets every check except the angle-bracket rule and the
bundled-path checks (the CODEX_ADAPTER profile). An agent under .claude/agents/
gets the agent checks. The two roster checks read agents/ only, because a
project-local agent belongs to no installed hook's roster.

Per <skill>/SKILL.md:
- the frontmatter parses as YAML (catches unquoted-scalar breakage);
- name equals the directory name (<=64 chars, lowercase letters/digits/hyphens);
- description is present and <=1024 chars (the Agent Skills spec cap);
- every key is an Agent Skills spec key (SPEC_KEYS) or a host extension this
  repo allows (HOST_KEYS);
- license is a non-empty string (repo policy, beyond the spec);
- name and description contain no < or >; metadata maps strings to strings;
  compatibility is a string of 1-500 characters;
- disable-model-invocation is a YAML boolean, and (unless the profile skips Codex
  parity) it is true exactly when the skill's agents/openai.yaml sets Codex's
  policy.allow_implicit_invocation: false;
- context is in CONTEXT_VALUES, and model is not haiku or a claude-haiku-* ID
  (not portable across providers);
- every relative markdown-link target and every backticked references/ or
  scripts/ path exists;
- every runnable script (a scripts/*.py with a __main__ guard) carries a PEP 723
  block with requires-python and dependencies, and declares every third-party
  import outside a try that catches ImportError (VENDORED_SCRIPTS are exempt);
- no markdown in the skill runs a runnable bundled script with python or python3,
  line continuations joined: the form is uv run <path> (VENDORED_SCRIPTS are
  exempt);
- a skill whose markdown runs a bundled script with uv run names uv in
  compatibility.
Every file the lint reads is decoded as UTF-8: a SKILL.md, policy or agent file that
is not valid UTF-8 is one error line, never a traceback. The bundled-invocation scan
skips a markdown file that is not valid UTF-8 with no line of its own; the link and
helper-path lints report that file.
A body (the lines after the closing frontmatter ---) over 500 lines prints one
WARN line to stderr; the exit code does not change.

--strict also fails a SKILL.md that carries a HOST_KEYS key or whose name
contains claude or anthropic. It is not part of the commit gate: run it before
a claude.ai upload or a spec-only validator run. Agents and commands are not
Agent Skills, so it leaves them alone.

Run: uv run --with pyyaml python build/check_frontmatter.py [--strict]
Exit 0 if clean; exit 1 with one line per violation.
'''
from __future__ import annotations

import argparse
import ast
import importlib.util
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import yaml

from fences import strip_fenced_blocks

REPO = Path(__file__).resolve().parent.parent
# The Agent Skills spec's fields (agentskills.io/specification), which every
# runtime that implements the spec accepts.
SPEC_KEYS = frozenset({'name', 'description', 'license', 'compatibility', 'metadata',
                       'allowed-tools'})
# Claude Code extensions this repo allows beside them. Gemini CLI and Codex load
# a skill that carries one; claude.ai uploads and spec-only validators reject
# them, which is what --strict checks.
HOST_KEYS = frozenset({'when_to_use', 'model', 'effort', 'context',
                       'disable-model-invocation', 'agent', 'argument-hint'})
# The spec caps compatibility at 500 characters.
COMPATIBILITY_CAP = 500
# The guide's skills.overview keeps a SKILL.md body under 500 lines; past it,
# the lint warns and does not fail (portability R1.7).
BODY_LINE_ADVISORY = 500
FRONTMATTER_RE = re.compile(r'^---\n(.*?)\n---\n', re.S)
# A scripts/*.py with this guard is runnable (portability R3.1).
MAIN_GUARD_RE = re.compile(r'''^if __name__ == ['"]__main__['"]\s*:''', re.M)
# PEP 723's reference regex for an inline script metadata block.
PEP723_RE = re.compile(
    r'(?m)^# /// (?P<type>[a-zA-Z0-9-]+)$\s(?P<content>(^#(| .*)$\s)+)^# ///$')
# Import names whose distribution is named differently. Other names match once
# both sides are normalized (PEP 503), so arviz_base matches arviz-base.
IMPORT_DISTRIBUTIONS = {'yaml': 'pyyaml', 'sklearn': 'scikit-learn', 'PIL': 'pillow'}
# Scripts copied byte for byte from upstream, which cannot carry a header. They
# are exempt from the two header rules and the invocation rule (owner decision
# D11, plan 53) only. Keys are skills/<skill>/scripts/<file>.
VENDORED_SCRIPTS: frozenset[str] = frozenset({'skills/write-with-asd-ste100/scripts/ste-lint.py'})
# A backslash line continuation, joined before the invocation scan so that
# python \ with the path on the next line is caught (portability R3.7).
CONTINUATION_RE = re.compile(r'\\\n[ \t]*')
# A documented path to a bundled script: <owner>/scripts/<file>.py or scripts/<file>.py.
SCRIPT_PATH_RE = re.compile(r'''(?:[^\s"'`()]*/)?scripts/[\w.-]+\.py''')
# The runner word right before a script path, after an optional opening quote.
# Accepted blind spots, left open by owner ruling (plan 118, Q7): a runner word
# not right before the path (python3 -u <path>, uv run --no-project <path>) is
# not seen, and the path form ../scripts/ does not resolve, so neither is
# checked. No skill markdown invoked a script in these forms at plan 53.
RUNNER_RE = re.compile(r'''(?:^|[\s`(])(?P<runner>python3?|uv run)\s+["']?$''')
# How a skill's markdown names its own directory.
THIS_SKILL = '<this-skill-dir>'
# Path owners that stand for a skill under another name: a wiki root's
# scripts/ holds the copies llm-wiki's bootstrap_wiki.py installs, named with
# or without braces.
PATH_ALIASES = {'$LLM_WIKI_ROOT': 'llm-wiki', '${LLM_WIKI_ROOT}': 'llm-wiki'}
# A path owner of . is the skill's own directory, as in ./scripts/tool.py.
THIS_DIR = '.'
# compatibility names uv as a word (portability R3.6).
UV_WORD_RE = re.compile(r'\buv\b')
DMI_KEY = 'disable-model-invocation'
# A skill name may not contain these words on claude.ai (portability R1.8).
RESERVED_NAME_WORDS = ('claude', 'anthropic')
# Codex reads a skill's invocation policy from this file
# (developers.openai.com/codex/skills).
CODEX_POLICY = Path('agents') / 'openai.yaml'
ANGLE_BRACKET_RE = re.compile(r'[<>]')
# `fork` is the only value Claude Code documents for `context` (run the skill in
# an isolated subagent). Any other value is a typo that silently no-ops at
# runtime, so it fails here instead — widen this set if the spec grows one.
CONTEXT_VALUES = frozenset({'fork'})
# A skill or command `model:` that is a Haiku: the bare `haiku` alias or any
# claude-haiku-* model ID, matched whole and case-insensitively. Auto mode drops
# Haiku 4.5 and keeps the session model, and the `haiku` alias means Haiku 5.5 on
# the Anthropic API but 4.5 on the other providers, so such a pin would apply on
# one and be ignored on another; it fails here instead. The ban is deliberately
# broader than what auto mode drops (owner, 2026-10-12, the register's
# no-haiku-skill-model). agents/*.md are not checked — a subagent's Haiku pin does
# apply. See specs/completed/skill-model-pin-removal.md.
AUTO_MODE_DROPPED_MODEL_RE = re.compile(r'haiku|claude-haiku-.+', re.IGNORECASE)
# One number, two different reasons — which is why the two messages below name
# different ones. For a SKILL.md it is the Agent Skills standard's cap
# (agentskills.io; see specs/completed/audit_1_3_26.md, which also records that
# Claude Code itself enforces no 1024 hard cap). No standard governs an
# agents/*.md, but every agent description loads into the Agent-tool listing, so
# agents are held to the same budget by analogy, not by spec.
DESCRIPTION_CAP = 1024
NAME_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
KNOWN_AGENT_TOOLS = {
    'Read', 'Grep', 'Glob', 'Bash', 'Write', 'Edit', 'WebFetch', 'WebSearch',
}
# Beyond the built-ins above, a tools entry may be an MCP tool (mcp__<server>
# or mcp__<server>__<tool>) or Agent, bare or naming the spawnable agent types
# as `Agent(worker, researcher)` (the guide's subagents.frontmatter).
AGENT_RESTRICTION_RE = re.compile(r'Agent(\([^()]*\))?')
MCP_TOOL_PREFIX = 'mcp__'
GUARD_PATH = REPO / 'hooks' / 'readonly-agent-guard.py'
# Its PINNED_AGENTS must equal the frontmatter names of the agents/*.md that set model:.
DISPATCH_GUARD_PATH = REPO / 'hooks' / 'dispatch-model-guard.py'
# Load-bearing marker, not a label: an agents/*.md carrying this heading is
# asserted to be in the guard's roster, and vice versa. debugger.md and
# docs-writer.md use a plain '## Contract' because theirs are not read-only.
READONLY_HEADING = '## Read-only contract'
# Anchored links (`](path.md#frag)`) are intentionally skipped, not validated —
# the fragment part isn't checked, only the path before it (see LINK_RE below,
# which already excludes '#' from the captured group).
LINK_RE = re.compile(r'\]\(([^)#\s]+)\)')
TICK_PATH_RE = re.compile(r'`((?:references|scripts)/[A-Za-z0-9._/-]+)`')


def split_tools(tools: object) -> list[str]:
    '''A tools value's entries. A YAML list is taken entry by entry; anything
    else is read as a comma-separated string, split only on commas outside
    parentheses, so `Agent(worker, researcher)` stays one entry.'''
    if isinstance(tools, list):
        return [str(t).strip() for t in tools if str(t).strip()]
    tools = str(tools)
    entries, depth, start = [], 0, 0
    for i, ch in enumerate(tools):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth = max(depth - 1, 0)
        elif ch == ',' and depth == 0:
            entries.append(tools[start:i])
            start = i + 1
    entries.append(tools[start:])
    return [e.strip() for e in entries if e.strip()]


def known_agent_tool(tool: str) -> bool:
    '''A built-in tool, an MCP tool, or Agent with or without its type list.'''
    return (tool in KNOWN_AGENT_TOOLS or tool.startswith(MCP_TOOL_PREFIX)
            or AGENT_RESTRICTION_RE.fullmatch(tool) is not None)


def read_utf8(path: Path) -> tuple[str | None, list[str]]:
    '''The file's text, or None and one error line when it is not valid UTF-8, so a
    stray binary file is a violation and not a traceback.'''
    try:
        return path.read_text(encoding='utf-8'), []
    except UnicodeDecodeError:
        return None, [f'{path}: is not valid UTF-8 (UnicodeDecodeError)']


@dataclass(frozen=True)
class SkillProfile:
    '''Which optional SKILL.md checks apply. The name, description, context, model,
    key and metadata checks apply to every profile.
    license: the repo-policy license rule (portability R1.4).
    codex_parity: the disable-model-invocation / Codex policy file agreement (R1.6).
    bundled_paths: the link and backticked-path scan, the script header rule, the
        python-for-uv-run rule and the compatibility-names-uv rule.
    angle_brackets: the rule that name and description hold no < or > (R1.5).'''
    license: bool
    codex_parity: bool
    bundled_paths: bool
    angle_brackets: bool


# A skill under skills/, which installs.
SHIPPED = SkillProfile(True, True, True, True)
# A skill under .claude/skills/, which is Claude-only and never installs (plan 118, Q6).
PROJECT_LOCAL = SkillProfile(False, False, True, True)
# A generated Codex command skill under runtimes/codex/skills/ (plan 118, Q5): its
# description keeps the command's `<number|url>` usage, which is Anthropic's upload
# rule and not Codex's, and its body is a command body with no bundled files.
CODEX_ADAPTER = SkillProfile(license=True, codex_parity=True, bundled_paths=False, angle_brackets=False)


def _check_model_pin(md: Path, fm: dict) -> list[str]:
    '''Fail a skill or command `model:` that is a Haiku (AUTO_MODE_DROPPED_MODEL_RE).'''
    model = fm.get('model')
    if model is None or not AUTO_MODE_DROPPED_MODEL_RE.fullmatch(str(model)):
        return []
    return [f'{md}: model {model!r} is not portable: auto mode drops Haiku 4.5 and '
            'keeps the session model, and the haiku alias means Haiku 5.5 on the '
            'Anthropic API but 4.5 on other providers, so the pin applies on one '
            'and is ignored on another; put cheap work on a model-pinned subagent '
            'instead (specs/completed/skill-model-pin-removal.md)']


def _check_license(sk: Path, fm: dict) -> list[str]:
    '''Every SKILL.md names its license (portability R1.4: repo policy, beyond
    the spec), so a single-skill install still says how the skill is licensed.'''
    lic = fm.get('license')
    if isinstance(lic, str) and lic.strip():
        return []
    return [f'{sk}: license is required, a non-empty string (repo policy, beyond the Agent Skills spec)']


def _check_value_shapes(sk: Path, fm: dict, angle_brackets: bool) -> list[str]:
    '''The value shapes the Agent Skills spec defines: no < or > in name or
    description (unless angle_brackets is False), metadata as a string-to-string
    map, compatibility as a string of 1 to COMPATIBILITY_CAP characters.'''
    errs = [f'{sk}: {key} contains < or >' for key in ('name', 'description')
            if angle_brackets and ANGLE_BRACKET_RE.search(str(fm.get(key) or ''))]
    if 'metadata' in fm:
        meta = fm['metadata']
        if meta is None:
            errs.append(f'{sk}: metadata is null; remove the key or map strings to strings')
        elif not (isinstance(meta, dict)
                  and all(isinstance(k, str) and isinstance(v, str) for k, v in meta.items())):
            errs.append(f'{sk}: metadata must map strings to strings '
                        '(quote a value such as version: "1.0")')
    if 'compatibility' in fm:
        compat = fm['compatibility']
        if not (isinstance(compat, str) and 1 <= len(compat.strip()) <= COMPATIBILITY_CAP):
            errs.append(f'{sk}: compatibility must be a string of 1-{COMPATIBILITY_CAP} characters')
    return errs


def _check_dmi_is_boolean(sk: Path, fm: dict) -> list[str]:
    '''disable-model-invocation, when set, is a YAML boolean: a quoted 'true' is a
    string, which disables nothing (portability R1.6).'''
    dmi = fm.get(DMI_KEY)
    if DMI_KEY in fm and not isinstance(dmi, bool):
        return [f'{sk}: {DMI_KEY} must be a YAML boolean, got {dmi!r}']
    return []


def _check_invocation_parity(skill_dir: Path, fm: dict) -> list[str]:
    '''disable-model-invocation and Codex's policy.allow_implicit_invocation
    agree (portability R1.6), so a manual-only skill cannot auto-fire in Codex.
    A non-boolean value skips the parity check, but an unparseable policy file
    is still reported.'''
    sk = skill_dir / 'SKILL.md'
    dmi = fm.get(DMI_KEY)
    errs = _check_dmi_is_boolean(sk, fm)
    policy_file = skill_dir / CODEX_POLICY
    if not policy_file.is_file():
        if dmi is True:
            return [f'{sk}: {DMI_KEY}: true needs {CODEX_POLICY} with '
                    'policy.allow_implicit_invocation: false, so Codex keeps the skill manual-only too']
        return errs
    policy_text, read_errs = read_utf8(policy_file)
    if policy_text is None:
        return errs + read_errs
    try:
        data = yaml.safe_load(policy_text)
    except yaml.YAMLError as exc:
        return errs + [f'{policy_file}: does not parse as YAML ({type(exc).__name__})']
    if errs:
        return errs
    policy = data.get('policy') if isinstance(data, dict) else None
    allow = policy.get('allow_implicit_invocation') if isinstance(policy, dict) else None
    if dmi is True and allow is not False:
        return [f'{policy_file}: must set policy.allow_implicit_invocation: false, '
                f'because SKILL.md sets {DMI_KEY}: true']
    if dmi is not True and allow is False:
        return [f'{sk}: {CODEX_POLICY} sets policy.allow_implicit_invocation: false, '
                f'so {DMI_KEY} must be true']
    return []


def _is_runnable(script: Path) -> bool:
    '''Whether the script carries a __main__ guard. A script that is not valid UTF-8
    counts as runnable, so check_script_headers reports it.'''
    text, _ = read_utf8(script)
    return text is None or MAIN_GUARD_RE.search(text) is not None


def runnable_scripts(skill_dir: Path) -> list[Path]:
    '''The skill's scripts/*.py files that carry a __main__ guard.'''
    return [p for p in sorted((skill_dir / 'scripts').glob('*.py')) if _is_runnable(p)]


def script_metadata(text: str) -> dict | None:
    '''The parsed PEP 723 script block, or None when there is none. Raises
    tomllib.TOMLDecodeError when the block does not parse.'''
    block = next((m for m in PEP723_RE.finditer(text) if m.group('type') == 'script'), None)
    if block is None:
        return None
    content = ''.join(line[2:] if line.startswith('# ') else line[1:]
                      for line in block.group('content').splitlines(keepends=True))
    return tomllib.loads(content)


def _normalize_distribution(name: str) -> str:
    return re.sub(r'[-_.]+', '-', name).lower()


# Exception names whose handler catches an ImportError: it, its subclass, and their bases.
IMPORT_ERROR_CATCHERS = frozenset({'ImportError', 'ModuleNotFoundError', 'Exception', 'BaseException'})


def _catches_import_error(handler: ast.ExceptHandler) -> bool:
    '''A bare handler, or one naming IMPORT_ERROR_CATCHERS (alone or in a tuple).'''
    if handler.type is None:
        return True
    caught = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
    return any(isinstance(t, ast.Name) and t.id in IMPORT_ERROR_CATCHERS for t in caught)


def required_imports(tree: ast.Module, siblings: set[str]) -> set[str]:
    '''Top-level names of the third-party modules a script imports, at any depth,
    except inside a try or try/except* that catches ImportError (portability R3.4:
    those are optional), by name or through a bare except, Exception or BaseException.
    The stdlib and sibling modules are left out.'''
    optional: set[int] = set()
    for node in ast.walk(tree):
        if (isinstance(node, (ast.Try, ast.TryStar))
                and any(_catches_import_error(h) for h in node.handlers)):
            optional.update(id(sub) for stmt in node.body for sub in ast.walk(stmt))
    names: set[str] = set()
    for node in ast.walk(tree):
        if id(node) in optional:
            continue
        if isinstance(node, ast.Import):
            names.update(alias.name.split('.')[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split('.')[0])
    return {n for n in names if n not in sys.stdlib_module_names and n not in siblings}


def check_script_headers(skill_dir: Path, vendored: frozenset[str] = VENDORED_SCRIPTS) -> list[str]:
    '''Each runnable script carries a PEP 723 block with requires-python and a
    dependencies list that declares every required third-party import
    (portability R3.7), so `uv run <path>` builds the environment it needs.'''
    errs: list[str] = []
    for script in runnable_scripts(skill_dir):
        if f'skills/{skill_dir.name}/scripts/{script.name}' in vendored:
            continue
        text, read_errs = read_utf8(script)
        if text is None:
            errs += read_errs
            continue
        try:
            meta = script_metadata(text)
        except tomllib.TOMLDecodeError as exc:
            errs.append(f'{script}: the PEP 723 script block does not parse ({exc})')
            continue
        if meta is None:
            errs.append(f'{script}: a runnable script needs a PEP 723 script block, '
                        'so uv run can build its environment')
            continue
        if not isinstance(meta.get('requires-python'), str):
            errs.append(f'{script}: the PEP 723 block needs requires-python')
        deps = meta.get('dependencies')
        if not (isinstance(deps, list) and all(isinstance(d, str) for d in deps)):
            errs.append(f'{script}: the PEP 723 block needs a dependencies list ([] for a stdlib-only script)')
            continue
        declared = {_normalize_distribution(re.split(r'[\s<>=!~;\[(]', d.strip(), maxsplit=1)[0])
                    for d in deps}
        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            errs.append(f'{script}: does not parse as Python ({exc.msg}, line {exc.lineno})')
            continue
        siblings = {p.stem for p in script.parent.glob('*.py')}
        for name in sorted(required_imports(tree, siblings)):
            dist = IMPORT_DISTRIBUTIONS.get(name, name)
            if _normalize_distribution(dist) not in declared:
                alias = f' (as {dist})' if dist != name else ''
                errs.append(f'{script}: imports {name}, which its PEP 723 dependencies do not declare{alias}')
    return errs


def resolve_bundled_script(path: str, skill_dir: Path) -> Path | None:
    '''The runnable bundled script a documented path names, or None. The owner
    before scripts/ is THIS_SKILL, THIS_DIR, a PATH_ALIASES key or a skill
    directory name; a bare scripts/<file>.py is this skill's.'''
    parts = path.split('/')
    owner = parts[-3] if len(parts) >= 3 else THIS_SKILL
    skill = skill_dir.name if owner in (THIS_SKILL, THIS_DIR) else PATH_ALIASES.get(owner, owner)
    script = skill_dir.parent / skill / 'scripts' / parts[-1]
    if script.is_file() and _is_runnable(script):
        return script
    return None


def bundled_invocations(skill_dir: Path) -> list[tuple[Path, str, str, Path | None]]:
    '''(markdown file, runner, path as written, resolved script) for each place the
    skill's markdown runs a runnable bundled script with python, python3 or uv run,
    in file order. A markdown file with a hidden part in its path inside the skill
    (.pytest_cache/, .draft.md) is skipped, and so is one that is not valid UTF-8.
    The check reads the path inside the skill, never the absolute path, because a
    skill may sit under .claude/skills/.'''
    found = []
    for md in sorted(skill_dir.rglob('*.md')):
        if any(part.startswith('.') for part in md.relative_to(skill_dir).parts):
            continue
        text, _ = read_utf8(md)
        if text is None:
            continue
        text = CONTINUATION_RE.sub(' ', text)
        for m in SCRIPT_PATH_RE.finditer(text):
            line_start = text.rfind('\n', 0, m.start()) + 1
            runner = RUNNER_RE.search(text[line_start:m.start()])
            if not runner:
                continue
            script = resolve_bundled_script(m.group(), skill_dir)
            if script:
                found.append((md, runner.group('runner'), m.group(), script))
    return found


def check_invocations(skill_dir: Path, invocations: list[tuple[Path, str, str, Path | None]],
                      vendored: frozenset[str] = VENDORED_SCRIPTS) -> list[str]:
    '''The skill's markdown runs each bundled script as uv run <path>, which
    reads the script's header, never with python or python3 (portability R3.5).
    A vendored script has no header, so its documented runner stands. invocations
    is bundled_invocations(skill_dir), which check_skill computes once.'''
    errs: list[str] = []
    for md, runner, path, script in invocations:
        if runner == 'uv run' or f'skills/{script.parent.parent.name}/scripts/{script.name}' in vendored:
            continue
        errs.append(f'{md}: runs {path} with {runner}; use uv run {path}, '
                    "which reads the script's PEP 723 header")
    return errs


def _check_compatibility_names_uv(skill_dir: Path, fm: dict,
                                  invocations: list[tuple[Path, str, str, Path | None]]) -> list[str]:
    '''A skill whose markdown runs a bundled script with uv run names uv in
    compatibility (portability R3.6-R3.7), so a host can tell it needs uv.'''
    if not any(runner == 'uv run' for _, runner, _, _ in invocations):
        return []
    if UV_WORD_RE.search(str(fm.get('compatibility') or '')):
        return []
    return [f"{skill_dir / 'SKILL.md'}: its markdown runs a bundled script with uv run, "
            'so compatibility must name uv']


def check_skill(skill_dir: Path, profile: SkillProfile = SHIPPED) -> list[str]:
    '''The violations in one skill directory, under the checks its profile turns on.'''
    sk = skill_dir / 'SKILL.md'
    text, read_errs = read_utf8(sk)
    if text is None:
        return read_errs
    errs: list[str] = []
    m = FRONTMATTER_RE.match(text)
    if not m:
        return [f'{sk}: no frontmatter block']
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as exc:
        return [f'{sk}: frontmatter is not valid YAML ({type(exc).__name__})']
    if not isinstance(fm, dict):
        return [f'{sk}: frontmatter is not a mapping']

    name = fm.get('name', '')
    if name != skill_dir.name:
        errs.append(f'{sk}: name {name!r} does not match directory {skill_dir.name!r}')
    if len(name) > 64 or not NAME_RE.match(name or ''):
        errs.append(f'{sk}: name must be <=64 chars, lowercase letters/digits/hyphens')
    desc = (fm.get('description') or '').strip()
    if not desc:
        errs.append(f'{sk}: missing description')
    elif len(desc) > DESCRIPTION_CAP:
        errs.append(
            f'{sk}: description is {len(desc)} chars (spec cap {DESCRIPTION_CAP})')
    ctx = fm.get('context')
    if ctx is not None and ctx not in CONTEXT_VALUES:
        errs.append(f'{sk}: context must be one of {sorted(CONTEXT_VALUES)}, got {ctx!r}')
    errs += _check_model_pin(sk, fm)
    if profile.license:
        errs += _check_license(sk, fm)
    errs += _check_value_shapes(sk, fm, profile.angle_brackets)
    if profile.codex_parity:
        errs += _check_invocation_parity(skill_dir, fm)
    else:
        errs += _check_dmi_is_boolean(sk, fm)
    if profile.bundled_paths:
        invocations = bundled_invocations(skill_dir)
        errs += check_script_headers(skill_dir)
        errs += check_invocations(skill_dir, invocations)
        errs += _check_compatibility_names_uv(skill_dir, fm, invocations)
    for key in fm:
        if key not in SPEC_KEYS | HOST_KEYS:
            errs.append(f"{sk}: frontmatter key {key!r} is not allowed by this repo's lint")

    if profile.bundled_paths:
        # Scan links/paths in prose only — fenced code blocks hold teaching
        # examples and template snippets whose paths are not real files.
        prose = strip_fenced_blocks(text)
        for rel in LINK_RE.findall(prose) + TICK_PATH_RE.findall(prose):
            if rel.startswith(('http://', 'https://', 'mailto:')):
                continue
            if not (skill_dir / rel).exists() and not (REPO / rel.lstrip('./')).exists():
                errs.append(f'{sk}: referenced path does not exist: {rel}')
    return errs


def project_skill_dirs(root: Path) -> list[Path]:
    '''The directories under root/.claude/skills that hold a SKILL.md, sorted. A
    folder without one (a scratch folder, or a skill mid-edit) and a stray file are
    skipped, and so is a missing .claude/skills.'''
    base = root / '.claude' / 'skills'
    if not base.is_dir():
        return []
    return [d for d in sorted(base.iterdir()) if d.is_dir() and (d / 'SKILL.md').is_file()]


def skill_body_warning(skill_dir: Path) -> str | None:
    '''One WARN line for a SKILL.md body over BODY_LINE_ADVISORY lines, counted
    as wc -l counts the lines after the closing frontmatter ---.'''
    sk = skill_dir / 'SKILL.md'
    text, _ = read_utf8(sk)
    if text is None:
        return None  # check_skill reports the unreadable file
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None  # check_skill reports the missing block
    lines = text[m.end():].count('\n')
    if lines <= BODY_LINE_ADVISORY:
        return None
    return f'WARN {sk}: body is {lines} lines; the guide keeps a SKILL.md body under {BODY_LINE_ADVISORY}'


def strict_violations(skill_dir: Path) -> list[str]:
    '''The --strict profile (portability R1.8): host keys and reserved name
    words, which only a claude.ai upload or a spec-only validator rejects.'''
    sk = skill_dir / 'SKILL.md'
    fm, _ = _parse_frontmatter(sk)
    if fm is None:
        return []  # check_skill reports why
    errs = [f'{sk}: {key!r} is a Claude Code extension, not an Agent Skills spec key (--strict)'
            for key in sorted(set(fm) & HOST_KEYS)]
    name = str(fm.get('name') or '').lower()
    errs += [f'{sk}: name contains the reserved word {word!r} (--strict)'
             for word in RESERVED_NAME_WORDS if word in name]
    return errs


def _parse_frontmatter(md: Path) -> tuple[dict | None, list[str]]:
    text, read_errs = read_utf8(md)
    if text is None:
        return None, read_errs
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None, [f'{md}: no frontmatter block']
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as exc:
        return None, [f'{md}: frontmatter is not valid YAML ({type(exc).__name__})']
    if not isinstance(fm, dict):
        return None, [f'{md}: frontmatter is not a mapping']
    return fm, []


def check_agent_file(md: Path) -> list[str]:
    fm, errs = _parse_frontmatter(md)
    if fm is None:
        return errs
    # Case-insensitive: repo filenames stay lowercase, but agents/explore.md
    # must carry name "Explore" — Claude Code resolves agent types by the
    # frontmatter name alone, case-sensitively, and only the capitalized
    # name shadows the built-in Explore agent (probed on 2.1.219).
    if str(fm.get('name') or '').lower() != md.stem.lower():
        errs.append(f'{md}: name {fm.get("name")!r} does not match filename {md.stem!r}')
    # Every agent description loads into the Agent-tool listing, so agents are
    # on the same budget check_skill enforces on a SKILL.md — by analogy, not
    # by spec, so the message says 'listing budget' where check_skill says
    # 'spec cap'.
    desc = (fm.get('description') or '').strip()
    if not desc:
        errs.append(f'{md}: missing description')
    elif len(desc) > DESCRIPTION_CAP:
        errs.append(
            f'{md}: description is {len(desc)} chars (listing budget {DESCRIPTION_CAP})')
    tools = fm.get('tools')
    if tools is not None:
        unknown = [t for t in split_tools(tools) if not known_agent_tool(t)]
        if unknown:
            errs.append(f'{md}: unknown tools {unknown}')
    return errs


def check_command_file(md: Path) -> list[str]:
    fm, errs = _parse_frontmatter(md)
    if fm is None:
        return errs
    if not (fm.get('description') or '').strip():
        errs.append(f'{md}: missing description')
    # Commands stay off the skill-listing budget only because they opt out of
    # auto-invocation; guard the key that carries that decision. `is not True`
    # rejects a missing key, `false`, and a quoted 'true' (a string, which
    # disables nothing) alike.
    if fm.get('disable-model-invocation') is not True:
        errs.append(f'{md}: disable-model-invocation must be the YAML boolean true')
    errs += _check_model_pin(md, fm)
    return errs


def load_readonly_roster(guard_path: Path | None = None) -> frozenset[str]:
    '''Import READONLY_AGENTS from the hook script.

    The file is hyphenated (hook-script convention) so it is not importable by
    name; exec'ing it is safe because its main() sits behind __main__.
    '''
    path = guard_path or GUARD_PATH
    spec = importlib.util.spec_from_file_location('readonly_agent_guard', path)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return frozenset(module.READONLY_AGENTS)


def check_readonly_roster(agents_dir: Path | None = None,
                          roster: frozenset[str] | None = None) -> list[str]:
    '''Assert the guard's roster and the read-only agent files agree, both ways.

    Forward: a sixth read-only agent must not ship unguarded. Reverse: a roster
    entry must not outlive the agent it names. This is what makes the hook's
    hardcoded roster safe — drift fails here, at the commit that introduces it.
    '''
    d = agents_dir or (REPO / 'agents')
    if roster is None:
        try:
            roster = load_readonly_roster()
        except (FileNotFoundError, OSError, SyntaxError, AttributeError) as exc:
            return [f'{GUARD_PATH}: cannot load READONLY_AGENTS '
                    f'({type(exc).__name__}: {exc})']
    errs: list[str] = []
    marked: dict[str, Path] = {}
    for md in sorted(d.glob('*.md')):
        text, _ = read_utf8(md)  # check_agent_file reports a file that is not valid UTF-8
        if text is None or not any(ln.strip() == READONLY_HEADING for ln in text.splitlines()):
            continue
        fm, _ = _parse_frontmatter(md)
        marked[str((fm or {}).get('name') or md.stem)] = md
    for name, md in sorted(marked.items()):
        if name not in roster:
            errs.append(f'{md}: carries "{READONLY_HEADING}" but {name!r} is not in '
                        f'READONLY_AGENTS ({GUARD_PATH.name})')
    for name in sorted(roster):
        if name not in marked:
            errs.append(f'{GUARD_PATH}: READONLY_AGENTS entry {name!r} has no '
                        f'agents/*.md carrying "{READONLY_HEADING}"')
    return errs


def load_pinned_roster(guard_path: Path | None = None) -> frozenset[str]:
    '''Import PINNED_AGENTS from the dispatch-model hook, as load_readonly_roster does.'''
    path = guard_path or DISPATCH_GUARD_PATH
    spec = importlib.util.spec_from_file_location('dispatch_model_guard', path)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return frozenset(module.PINNED_AGENTS)


def check_pinned_roster(agents_dir: Path | None = None,
                        roster: frozenset[str] | None = None) -> list[str]:
    '''Assert the dispatch guard's PINNED_AGENTS and the model-pinned agents agree, both ways.

    Forward: an agent that pins `model:` but is missing from the roster would be
    denied a model-less dispatch it does not need. Reverse: a roster name with no
    pinned agent file would let a model-less dispatch inherit the session model.
    '''
    d = agents_dir or (REPO / 'agents')
    if roster is None:
        try:
            roster = load_pinned_roster()
        except (FileNotFoundError, OSError, SyntaxError, AttributeError) as exc:
            return [f'{DISPATCH_GUARD_PATH}: cannot load PINNED_AGENTS '
                    f'({type(exc).__name__}: {exc})']
    errs: list[str] = []
    pinned: dict[str, Path] = {}
    for md in sorted(d.glob('*.md')):
        fm, _ = _parse_frontmatter(md)
        if (fm or {}).get('model') not in (None, '', 'inherit'):
            pinned[str(fm.get('name') or md.stem)] = md
    for name, md in sorted(pinned.items()):
        if name not in roster:
            errs.append(f'{md}: agent pins model but is missing from PINNED_AGENTS '
                        'in hooks/dispatch-model-guard.py')
    for name in sorted(roster):
        if name not in pinned:
            errs.append(f'hooks/dispatch-model-guard.py: PINNED_AGENTS names {name!r}, '
                        'which no agents/*.md pins')
    return errs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Lint skill, agent and command frontmatter.')
    parser.add_argument('--strict', action='store_true',
                        help='also fail host keys and the reserved words claude and anthropic in a '
                             'SKILL.md; run before a claude.ai upload or a spec-only validator run')
    args = parser.parse_args(argv)
    errs: list[str] = []
    for d in sorted((REPO / 'skills').iterdir()):
        if d.is_dir() and (d / 'SKILL.md').exists():
            errs += check_skill(d)
            if args.strict:
                errs += strict_violations(d)
            warning = skill_body_warning(d)
            if warning:
                print(warning, file=sys.stderr)
    for d in project_skill_dirs(REPO):
        errs += check_skill(d, PROJECT_LOCAL)
    for d in sorted((REPO / 'runtimes' / 'codex' / 'skills').glob('*')):
        if (d / 'SKILL.md').is_file():
            errs += check_skill(d, CODEX_ADAPTER)
    for md in sorted((REPO / 'agents').glob('*.md')):
        errs += check_agent_file(md)
    for md in sorted((REPO / '.claude' / 'agents').glob('*.md')):
        errs += check_agent_file(md)
    for md in sorted((REPO / 'commands').glob('*.md')):
        errs += check_command_file(md)
    errs += check_readonly_roster()
    errs += check_pinned_roster()
    for e in errs:
        print(e)
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
