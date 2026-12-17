#!/usr/bin/env python3
# cc-guide: skills.locations commands.overview subagents.overview rules.rules-files rules.hierarchy @2.1.345
'''Install this repository's skills, runtime-native companion assets and user-level rules.

Examples:
  python3 install.py codex
  python3 install.py gemini --skill bayesian-workflow
  python3 install.py gemini --skill bayesian-workflow --companions
  python3 install.py claude --rule write-with-asd-ste100
  python3 install.py all --copy
  python3 install.py all --check

Symlinks are the default, so edits to installed items are live; re-run after a
pull that adds skills, agents, or commands.
A full install also includes each runtime's companion agents and commands, and
for Claude the user-level rules in USER_RULES; --no-rules leaves the rules out.
With the agents it installs the license files their `# license:` lines name, such as LICENSE-superpowers, in the same directory.
--skill installs the named skills plus what they cannot work without (the
DEPENDENCIES table in install.py); other companions only with --companions.
--rule installs a user-level rule (Claude only) and the skills it names, in
the same way. On Codex and Gemini it installs only skill dependencies.
--verify checks a Codex installation without changing it. Repeat the same
selection flags used for installation.
The installer never replaces a path it does not already manage, and a copy
manages none, so --copy needs old copies removed first. It checks every
destination before writing, so a conflict leaves nothing half-installed.
--check installs nothing. It lists the links in the runtime's directories that
point into this repository at a source that is gone, as a renamed, archived or
removed skill leaves them. It also lists every link into this repository left
in a directory the runtime no longer installs into (for gemini, ~/.gemini/commands
and ~/.gemini/agents). It exits 1 when it finds any. It never removes one.
'''
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path


REPO = Path(__file__).resolve().parent

# Hard dependencies: what a skill or command cannot work without because it
# runs or reads another skill's files or named sections, or runs a command.
# A handoff to a whole skill by name is not one. --skill follows them
# transitively; a command installs only where its runtime has command
# adapters, and never under --no-companions. build/test_runtime_support.py
# checks this table against the references in skill and command text.
DEPENDENCIES: dict[str, tuple[str, ...]] = {
  'command:deferred': ('skill:writing-plans',),
  'skill:clean-code': ('skill:clean-coder',),
  'skill:clean-coder': ('skill:clean-code',),
  'skill:derive-roadmap': ('command:deferred',),
  'skill:executing-plans': (
    'skill:requesting-code-review',
    'skill:subagent-driven-development',
    'skill:writing-plans',
  ),
  'skill:finishing-a-development-branch': (
    'command:deferred',
    'skill:requesting-code-review',
    'skill:writing-plans',
  ),
  'skill:recommend-visualization': ('skill:explore-data',),
  'skill:subagent-driven-development': (
    'skill:requesting-code-review',
    'skill:writing-plans',
  ),
  'skill:writing-plans': ('command:deferred',),
}

# Rules that install at user level, for Claude only, each with the skills that
# it names: a user-level rule loads in every session (a Cowork session skips a
# symlinked one), so a skill it points to must be installed with it. Every other
# rule in rules/ stays project-level, as README.md records.
# build/test_runtime_support.py checks each entry against the skill names in its
# rule's text.
USER_RULES: dict[str, tuple[str, ...]] = {
  'pr-lifecycle': (
    'brainstorming',
    'executing-plans',
    'prepare-handoff',
    'subagent-driven-development',
    'writing-plans',
  ),
  'write-with-asd-ste100': ('write-with-asd-ste100',),
}

# Where each runtime's links live, under the home directory: the parents of
# runtime_items()' destinations, which build/test_runtime_support.py checks.
# --check scans these.
RUNTIME_DIRECTORIES: dict[str, tuple[str, ...]] = {
  'claude': ('.claude/skills', '.claude/agents', '.claude/commands', '.claude/rules'),
  'codex': ('.agents/skills', '.codex/agents'),
  'gemini': ('.gemini/config/skills', '.gemini/config/agents'),
}

# Directories a runtime once installed into and no longer does. --check reports
# every link into this repository left there, dangling or not, since a live one
# can shadow the item at its new place. The gemini runtime moved to agy in 2026-11.
RETIRED_DIRECTORIES: dict[str, tuple[str, ...]] = {
  'gemini': ('.gemini/commands', '.gemini/agents'),
}

# .gitignore's generic entries, fixed here, for --copy where git keeps none of
# a skill's files; patterns added to .gitignore later do not apply.
FALLBACK_IGNORES = (
  '.DS_Store', '__pycache__', '*.pyc', '.pytest_cache', '.hypothesis',
  '.verify_venv', 'settings.local.json', '.sdd', 'review',
)


@dataclass(frozen=True)
class InstallItem:
  source: Path
  destination: Path


class InstallError(RuntimeError):
  pass


def skill_names() -> list[str]:
  return sorted(
    path.name
    for path in (REPO / 'skills').iterdir()
    if path.is_dir() and (path / 'SKILL.md').is_file()
  )


def selected_skills(requested: list[str] | None) -> list[str]:
  available = skill_names()
  if not requested:
    return available
  unknown = sorted(set(requested) - set(available))
  if unknown:
    raise InstallError(
      f'unknown skill(s): {", ".join(unknown)}; available: {", ".join(available)}'
    )
  return list(dict.fromkeys(requested))


def rule_names() -> list[str]:
  '''The user-level rules whose files exist in rules/.'''
  return sorted(name for name in USER_RULES if (REPO / 'rules' / f'{name}.md').is_file())


def selected_rules(requested: list[str]) -> list[str]:
  available = rule_names()
  unknown = sorted(set(requested) - set(available))
  if unknown:
    raise InstallError(
      f'unknown rule(s): {", ".join(unknown)}; available: {", ".join(available) or "none"}'
    )
  return list(dict.fromkeys(requested))


def with_dependencies(
  skills: list[str], commands: Collection[str] = ()
) -> tuple[list[str], list[str]]:
  '''Return the skills and commands these need, transitively, themselves included.'''
  closure: dict[str, None] = {}
  pending = [f'skill:{name}' for name in skills] + [f'command:{name}' for name in commands]
  while pending:
    node = pending.pop(0)
    if node not in closure:
      closure[node] = None
      pending.extend(DEPENDENCIES.get(node, ()))
  by_kind: dict[str, list[str]] = {'skill': [], 'command': []}
  for node in closure:
    kind, _, name = node.partition(':')
    by_kind[kind].append(name)
  return by_kind['skill'], by_kind['command']


def files(source_dir: Path, suffix: str) -> list[Path]:
  return sorted(path for path in source_dir.glob(f'*{suffix}') if path.is_file())


def file_items(source_dir: Path, suffix: str, destination_dir: Path) -> list[InstallItem]:
  return [
    InstallItem(source, destination_dir / source.name)
    for source in files(source_dir, suffix)
  ]


LICENSE_POINTER_RE = re.compile(r'^# license: .*$', re.M)
LICENSE_NAME_RE = re.compile(r'\bLICENSE-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*')


def pointed_licenses(source: Path) -> list[str]:
  names: list[str] = []
  for line in LICENSE_POINTER_RE.findall(source.read_text()):
    for name in LICENSE_NAME_RE.findall(line):
      if name not in names:
        names.append(name)
  return names


def agent_license_items(
  agent_items: list[InstallItem], destination_dir: Path
) -> list[InstallItem]:
  items: dict[str, InstallItem] = {}
  for agent in agent_items:
    for name in pointed_licenses(agent.source):
      if name in items:
        continue
      if not (REPO / name).is_file():
        raise InstallError(
          f'{agent.source.relative_to(REPO)}: license pointer names {name}, '
          'which is not a file at the repository root'
        )
      items[name] = InstallItem(REPO / name, destination_dir / name)
  return list(items.values())


def folder_items(source_dir: Path, destination_dir: Path) -> list[InstallItem]:
  return [
    InstallItem(source, destination_dir / source.name)
    for source in sorted(source_dir.iterdir())
    if source.is_dir()
  ]


def runtime_items(
  runtime: str,
  home: Path,
  skills: list[str],
  *,
  companions: bool,
  commands: Collection[str] = (),
  rules: Collection[str] = (),
) -> list[InstallItem]:
  runtimes = REPO / 'runtimes'
  rule_items: list[InstallItem] = []
  if runtime == 'claude':
    skill_root = home / '.claude' / 'skills'
    agent_dir = home / '.claude' / 'agents'
    agent_items = file_items(REPO / 'agents', '.md', agent_dir)
    command_items = file_items(REPO / 'commands', '.md', home / '.claude' / 'commands')
    rule_items = [
      InstallItem(REPO / 'rules' / f'{name}.md', home / '.claude' / 'rules' / f'{name}.md')
      for name in rules
    ]
  elif runtime == 'codex':
    skill_root = home / '.agents' / 'skills'
    agent_dir = home / '.codex' / 'agents'
    agent_items = file_items(runtimes / 'codex' / 'agents', '.toml', agent_dir)
    # Codex runs a skill as $<name>, so the command adapters are skills there too.
    command_items = folder_items(runtimes / 'codex' / 'skills', skill_root)
  elif runtime == 'gemini':
    # Antigravity CLI (agy), Gemini CLI's successor, reads global skills from
    # ~/.gemini/config/skills, and a skill is its slash command, so the command
    # adapters are skills there too. Its main agent dispatches an agent from
    # ~/.gemini/config/agents but not from ~/.gemini/agents (agy 1.5.7, probed).
    skill_root = home / '.gemini' / 'config' / 'skills'
    agent_dir = home / '.gemini' / 'config' / 'agents'
    agent_items = file_items(runtimes / 'gemini' / 'agents', '.md', agent_dir)
    command_items = folder_items(runtimes / 'gemini' / 'skills', skill_root)
  else:
    raise InstallError(f'unsupported runtime: {runtime}')
  skill_items = [InstallItem(REPO / 'skills' / name, skill_root / name) for name in skills]
  if companions:
    license_items = agent_license_items(agent_items, agent_dir)
    return skill_items + rule_items + agent_items + license_items + command_items
  required = [item for item in command_items if item.source.stem in commands]
  return skill_items + rule_items + required


def plan(
  runtime: str,
  home: Path,
  skills: list[str],
  *,
  companions: bool,
  commands: Collection[str] = (),
  rules: Collection[str] = (),
) -> list[InstallItem]:
  runtimes = ('claude', 'codex', 'gemini') if runtime == 'all' else (runtime,)
  by_location: dict[Path, InstallItem] = {}
  for name in runtimes:
    items = runtime_items(
      name, home, skills, companions=companions, commands=commands, rules=rules
    )
    for item in items:
      location = physical_location(item.destination)
      existing = by_location.get(location)
      if existing is None:
        by_location[location] = item
      elif existing.source != item.source:
        alias = (
          '' if existing.destination == item.destination
          else f' (also reached as {item.destination})'
        )
        raise InstallError(
          f'conflicting sources for {existing.destination}{alias}: '
          f'{existing.source} and {item.source}'
        )
  return list(by_location.values())


def physical_location(destination: Path) -> Path:
  # Two runtime directories can be one directory through a symlink. Resolve
  # the parent only, so a managed symlink at the leaf keeps its own name.
  # Python 3.9 raises RuntimeError on a symlink loop; plan by the path as
  # written and let the write report it, as later Pythons do.
  try:
    return destination.parent.resolve() / destination.name
  except (OSError, RuntimeError):
    return destination


def is_managed_symlink(item: InstallItem) -> bool:
  if not item.destination.is_symlink():
    return False
  try:
    return item.destination.resolve() == item.source.resolve()
  except (OSError, RuntimeError):  # a symlink loop is never ours
    return False


def destination_state(item: InstallItem, *, copy: bool) -> str:
  destination = item.destination
  if not (destination.exists() or destination.is_symlink()):
    return 'absent'
  if not copy and is_managed_symlink(item):
    return 'managed'
  return 'unmanaged'


def preflight(
  items: list[InstallItem],
  *,
  copy: bool,
  copies: dict[Path, list[Path]] | None = None,
) -> None:
  unmanaged = [
    item.destination
    for item in items
    if destination_state(item, copy=copy) == 'unmanaged'
  ]
  if unmanaged:
    noun = 'path' if len(unmanaged) == 1 else 'paths'
    listing = ''.join(f'\n  {path}' for path in unmanaged)
    raise InstallError(
      f'refusing to replace existing unmanaged {noun}; nothing was installed:{listing}'
    )
  if copy:
    check_copy_sources(items, copies or {})


def check_copy_sources(items: list[InstallItem], copies: dict[Path, list[Path]]) -> None:
  # Only what would be copied: a venv's links inside an ignored dir are fine.
  linked = [item.source for item in items if item.source.is_symlink()]
  for source, files in copies.items():
    linked += [source / path for path in files if (source / path).is_symlink()]
  if linked:
    listing = ''.join(f'\n  {path}' for path in linked)
    raise InstallError(
      f'--copy would follow these symlinks, so nothing was installed:{listing}'
    )
  # git lists a nested repository or submodule as one directory entry.
  nested = [
    source / path
    for source, files in copies.items()
    for path in files
    if (source / path).is_dir()
  ]
  if nested:
    listing = ''.join(f'\n  {path}' for path in nested)
    raise InstallError(
      f'--copy cannot copy these nested repositories, so nothing was installed:{listing}'
    )


def repo_roots() -> list[Path]:
  '''This checkout, plus the main checkout when this one is a linked worktree:
  the links in a home directory usually point at the main checkout.'''
  roots = [REPO]
  try:
    common = subprocess.run(
      ['git', 'rev-parse', '--git-common-dir'],
      cwd=REPO,
      env=git_env(),
      capture_output=True,
      text=True,
      check=True,
    ).stdout.strip()
  except (OSError, subprocess.CalledProcessError):
    return roots
  git_dir = (REPO / common).resolve()
  if git_dir.name == '.git' and git_dir.parent != REPO:
    roots.append(git_dir.parent)
  return roots


def runtime_scope(
  directories: dict[str, tuple[str, ...]], runtime: str
) -> dict[str, tuple[str, ...]]:
  '''The runtime's entries of a directory table, or every runtime's for all.'''
  return directories if runtime == 'all' else {runtime: directories.get(runtime, ())}


def repo_links(home: Path, by_runtime: dict[str, tuple[str, ...]]) -> list[tuple[Path, Path]]:
  '''The links in these directories that point into this repository, each with
  the path it points at, once per physical entry.'''
  roots = repo_roots()
  seen: set[Path] = set()
  found: list[tuple[Path, Path]] = []
  for relatives in by_runtime.values():
    for relative in relatives:
      directory = home / relative
      if not directory.is_dir():
        continue
      for entry in sorted(directory.iterdir()):
        location = physical_location(entry)  # two roots can be one directory
        if location in seen or not entry.is_symlink():
          continue
        seen.add(location)
        try:
          target = entry.resolve()
        except (OSError, RuntimeError):  # a symlink loop points nowhere
          continue
        if any(target.is_relative_to(root) for root in roots):
          found.append((entry, target))
  return found


def dangling_links(runtime: str, home: Path) -> list[tuple[Path, Path]]:
  '''The links in the runtime's directories that point into this repository at a
  source that is gone, each with the path it points at.

  plan() visits only the repository's current items, so a link left by a renamed,
  archived or removed skill, or one into a removed worktree, never reaches it.
  '''
  links = repo_links(home, runtime_scope(RUNTIME_DIRECTORIES, runtime))
  return [(link, target) for link, target in links if not link.exists()]


def retired_links(runtime: str, home: Path) -> list[tuple[Path, Path]]:
  '''Every link into this repository left in a directory the runtime no longer
  installs into, each with the path it points at. A link that a retired directory
  only shows through an alias of an active one is the active link, so it stays.'''
  active = {
    physical_location(link)
    for link, _ in repo_links(home, runtime_scope(RUNTIME_DIRECTORIES, runtime))
  }
  links = repo_links(home, runtime_scope(RETIRED_DIRECTORIES, runtime))
  return [(link, target) for link, target in links if physical_location(link) not in active]


def link_noun(count: int) -> str:
  return 'link' if count == 1 else 'links'


def check_links(runtime: str, home: Path) -> int:
  dangling = dangling_links(runtime, home)
  retired = retired_links(runtime, home)
  for link, target in dangling:
    print(f'dangling {link} -> {target}')
  for link, target in retired:
    print(f'retired {link} -> {target}')
  if not dangling and not retired:
    print('ok: no link into this repository is broken')
    return 0
  if dangling:
    print(
      f'install: {len(dangling)} dangling {link_noun(len(dangling))} into this repository; '
      'install never removes a link, so delete each stale one with rm',
      file=sys.stderr,
    )
  if retired:
    print(
      f'install: {len(retired)} {link_noun(len(retired))} into this repository in a '
      'directory this runtime no longer installs into; delete each one with rm',
      file=sys.stderr,
    )
  return 1


def git_env() -> dict[str, str]:
  # A hook or shell may export GIT_DIR, GIT_INDEX_FILE, and the like, which
  # would point git at another repository's index.
  local = subprocess.run(
    ['git', 'rev-parse', '--local-env-vars'], capture_output=True, text=True, check=True
  ).stdout.split()
  return {name: value for name, value in os.environ.items() if name not in local}


def kept_files(source: Path) -> list[Path] | None:
  '''Files under source that git keeps: tracked, or untracked and not ignored.

  None when git keeps none of them: no git, not a checkout, or source ignored whole.
  '''
  try:
    listing = subprocess.run(
      ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
      cwd=source,
      env=git_env(),
      capture_output=True,
      check=True,
    ).stdout
  except (OSError, subprocess.CalledProcessError):
    return None
  files = [Path(os.fsdecode(entry)) for entry in listing.split(b'\0') if entry]
  # --cached also lists tracked files deleted from the working tree; exists()
  # would drop a dangling link too, hiding it from the symlink refusal.
  return [
    path for path in files if (source / path).exists() or (source / path).is_symlink()
  ] or None


def copy_list(source: Path) -> list[Path]:
  '''The files --copy writes for source, relative to it: what git keeps, or,
  when git keeps none of them, everything outside FALLBACK_IGNORES. A symlink
  or nested repository appears as one entry, never descended into.'''
  kept = kept_files(source)
  if kept is not None:
    return kept

  def fallback_ignores(name: str) -> bool:
    return any(fnmatch.fnmatch(name, pattern) for pattern in FALLBACK_IGNORES)

  found: list[Path] = []
  for directory, subdirectories, filenames in os.walk(source):
    here = Path(directory)
    subdirectories[:] = [name for name in subdirectories if not fallback_ignores(name)]
    # As git lists it: a nested repository is one entry, which preflight() refuses.
    nested = [
      name
      for name in subdirectories
      if not (here / name).is_symlink() and (here / name / '.git').exists()
    ]
    subdirectories[:] = [name for name in subdirectories if name not in nested]
    found += [(here / name).relative_to(source) for name in nested]
    found += [
      (here / name).relative_to(source)
      for name in subdirectories
      if (here / name).is_symlink()
    ]
    found += [
      (here / name).relative_to(source)
      for name in filenames
      if not fallback_ignores(name)
    ]
  return found


def copy_files(source: Path, destination: Path, files: list[Path]) -> None:
  for path in files:
    (destination / path).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / path, destination / path)


def install_item(
  item: InstallItem,
  *,
  copy: bool,
  dry_run: bool,
  files: list[Path] | None = None,
) -> str:
  destination = item.destination
  state = destination_state(item, copy=copy)
  if state == 'managed':
    return f'unchanged {destination}'
  if state == 'unmanaged':
    raise InstallError(f'refusing to replace existing unmanaged path: {destination}')
  if dry_run:
    action = 'copy' if copy else 'link'
    return f'would {action} {item.source} -> {destination}'
  destination.parent.mkdir(parents=True, exist_ok=True)
  if copy:
    if item.source.is_dir():
      if files is None:
        files = copy_list(item.source)
      copy_files(item.source, destination, files)
    else:
      shutil.copy2(item.source, destination)
    return f'copied {item.source} -> {destination}'
  destination.symlink_to(item.source, target_is_directory=item.source.is_dir())
  return f'linked {item.source} -> {destination}'


def codex_expectations(
  home: Path, skills: list[str], commands: list[str], companions: bool,
) -> dict[InstallItem, list[Path]]:
  '''Plan from canonical names so lost adapters still count against the install.'''
  skill_root, agent_dir = (home / name for name in RUNTIME_DIRECTORIES['codex'])
  adapters = REPO / 'runtimes/codex'
  expected: dict[InstallItem, list[Path]] = {}
  for name in skills:
    source = REPO / 'skills' / name
    inputs = [source / 'SKILL.md']
    if name == 'dispatching-parallel-agents':
      inputs.append(source / 'agents/openai.yaml')
    expected[InstallItem(source, skill_root / name)] = inputs

  if companions:
    for canonical in sorted((REPO / 'agents').iterdir()):
      if canonical.suffix != '.md' or not canonical.is_file():
        continue
      source = adapters / 'agents' / canonical.with_suffix('.toml').name
      expected[InstallItem(source, agent_dir / source.name)] = [source]
      for name in pointed_licenses(canonical):
        expected[InstallItem(REPO / name, agent_dir / name)] = [REPO / name]

  for name in commands:
    source = adapters / 'skills' / name
    expected[InstallItem(source, skill_root / name)] = [
      source / 'SKILL.md', source / 'agents/openai.yaml',
    ]
  return expected


def compare_copy(item: InstallItem) -> tuple[str, list[str]]:
  source, destination = item.source, item.destination
  directory = not source.is_symlink() and source.is_dir()
  files = copy_list(source) if directory else []
  check_copy_sources([item], {source: files})
  for relative in files:
    original = source / relative
    if not original.is_file():
      raise InstallError(f'not a regular file: {original}')
  try:
    mode = destination.lstat().st_mode
  except FileNotFoundError:
    return 'missing', []
  except NotADirectoryError:
    return 'wrong kind', []
  if not directory:
    if not stat.S_ISREG(mode):
      return 'wrong kind', []
    if not source.is_file():
      raise InstallError(f'not a regular file: {source}')
    if source.read_bytes() != destination.read_bytes():
      return 'different copy', [source.name]
    return 'present', []
  if not stat.S_ISDIR(mode):
    return 'wrong kind', []

  # Only descend through real directories. Missing descendants of a link
  # remain in differences even if its target has the expected bytes.
  expected = set(files)
  differences = expected.copy()
  extras = []
  pending = [destination]
  while pending:
    for path in pending.pop().iterdir():
      relative = path.relative_to(destination)
      mode = path.lstat().st_mode
      if stat.S_ISDIR(mode):
        pending.append(path)
      elif relative not in expected:
        extras.append(str(relative))
      elif stat.S_ISREG(mode):
        if path.read_bytes() == (source / relative).read_bytes():
          differences.remove(relative)
  details = [str(path) for path in sorted(differences)]
  details.extend(f'unexpected {path}' for path in sorted(extras))
  return ('different copy' if differences else 'present'), details


def compare_item(item: InstallItem, copy: bool) -> tuple[str, list[str]]:
  if copy:
    return compare_copy(item)
  path = item.destination
  if path.is_symlink():
    if not path.exists():
      return 'dangling', []
    if is_managed_symlink(item):
      return 'present', []
    return 'wrong target', []
  return ('wrong kind' if path.exists() else 'missing'), []


def verify_codex(
  home: Path, skills: list[str], commands: list[str], companions: bool,
  suppressed: list[str], copy: bool, argv: list[str],
) -> int:
  expected = codex_expectations(home, skills, commands, companions)
  # In copy mode even the diagnostics must stop at the chosen home.
  # Resolving a managed component could expose a linked directory's contents.
  for root in RUNTIME_DIRECTORIES['codex']:
    location = home.resolve() / root if copy else (home / root).resolve()
    print(f'root {location}')
  configured = os.environ.get('CODEX_HOME')
  config_path = Path.absolute if copy else Path.resolve
  if configured and config_path(Path(configured).expanduser()) != config_path(home / '.codex'):
    print(f'CODEX_HOME={configured} differs from {home / ".codex"}; discovery unverified',
          file=sys.stderr)
  # argparse also accepts unambiguous long-option prefixes.
  replay = [
    '--dry-run' if arg.startswith('--v') and '--verify'.startswith(arg) else arg
    for arg in argv
  ]
  print('preview:', shlex.join([sys.executable, str(REPO / 'install.py'), *replay]))

  counts: dict[str, int] = {'present': 0, 'missing': 0}
  for item, inputs in expected.items():
    absent = [str(path.relative_to(REPO)) for path in inputs if not path.is_file()]
    if absent:
      state, details = 'missing input', absent
    elif copy and any(
      (home / parent).is_symlink()
      for parent in reversed(item.destination.relative_to(home).parents)
      if parent != Path('.')
    ):
      state, details = 'wrong kind', []
    else:
      state, details = compare_item(item, copy)
    counts[state] = counts.get(state, 0) + 1
    print(state, item.destination)
    for detail in details:
      print(f'  {detail}')
  matches = counts['present'] == len(expected)
  print(f'expected={len(expected)}', *(f'{key}={n}' for key, n in counts.items()))
  print('files=match' if matches else 'files=differ')
  for name in skills:
    for command in with_dependencies([name])[1]:
      if command in suppressed:
        print(f'incomplete {name} -> {command} (skipped by --no-companions)')
  return int(not matches or bool(suppressed))


def main(argv: list[str] | None = None) -> int:
  parser = argparse.ArgumentParser(
    description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
  )
  parser.add_argument('runtime', choices=('claude', 'codex', 'gemini', 'all'))
  parser.add_argument(
    '--skill',
    action='append',
    dest='skills',
    metavar='NAME',
    help='install this skill instead of all skills (repeatable), plus the '
    'skills and commands it depends on; other companions are then skipped '
    'unless --companions is given',
  )
  rule_options = parser.add_mutually_exclusive_group()
  rule_options.add_argument(
    '--rule',
    action='append',
    dest='rules',
    metavar='NAME',
    help='install this user-level rule (repeatable; Claude only) and the skills '
    'it names, instead of everything; other companions are then skipped unless '
    '--companions is given',
  )
  rule_options.add_argument(
    '--no-rules',
    action='store_true',
    help='leave the user-level rules out of a full Claude install; skills, '
    'agents and commands are unaffected',
  )
  parser.add_argument(
    '--companions',
    action=argparse.BooleanOptionalAction,
    help="also install the runtime's agents and commands; "
    'default: on for a full install, off with --skill or --rule; turning it off '
    'also drops the commands a skill requires',
  )
  parser.add_argument(
    '--copy',
    action='store_true',
    help='copy instead of symlinking; README.md says what a copy leaves out',
  )
  parser.add_argument('--dry-run', action='store_true', help='show actions without writing')
  parser.add_argument(
    '--check',
    action='store_true',
    help='install nothing; list the links into this repository whose source is '
    'gone and exit 1 if there are any (takes no other option)',
  )
  parser.add_argument(
    '--home',
    type=Path,
    default=Path.home(),
    help=argparse.SUPPRESS,
  )
  parser.add_argument('--verify', action='store_true', help='verify Codex destinations')
  argv = sys.argv[1:] if argv is None else argv
  args = parser.parse_args(argv)
  if args.verify and (args.runtime != 'codex' or args.check or args.dry_run):
    parser.error('--verify requires codex and cannot be used with --check or --dry-run')
  if args.check:
    if (
      args.skills or args.rules or args.no_rules or args.companions is not None
      or args.copy or args.dry_run
    ):
      parser.error('--check installs nothing, so it takes no option besides the runtime')
    return check_links(args.runtime, args.home.expanduser())
  selective = bool(args.skills or args.rules)
  companions = not selective if args.companions is None else args.companions
  try:
    rules = selected_rules(args.rules or []) if selective else rule_names()
    if args.no_rules:
      rules = []
    if args.rules and args.runtime == 'codex':
      print('install: codex --rule supplies dependencies only; rule files are Claude only',
            file=sys.stderr)
    if args.rules and args.runtime == 'gemini':
      print(
        f'install: {args.runtime} has no rules, so --rule installs only the skills '
        'it names; rules are Claude only',
        file=sys.stderr,
      )
    named = (args.skills or []) + [skill for rule in rules for skill in USER_RULES[rule]]
    skills = selected_skills(named if selective else None)
    commands: list[str] = []
    if selective or args.verify:
      # --companions installs every command, so their dependencies come too.
      if companions and args.verify:
        # iterdir propagates an unreadable directory instead of silently globbing none.
        commands = sorted(
          path.stem for path in (REPO / 'commands').iterdir()
          if path.suffix == '.md' and path.is_file()
        )
      elif companions:
        commands = [path.stem for path in files(REPO / 'commands', '.md')]
      skills, commands = with_dependencies(skills, commands)
    suppressed = commands if args.companions is False else []
    if args.companions is False:
      commands = []
    if args.verify:
      return verify_codex(
        args.home.expanduser(), skills, commands, companions, suppressed, args.copy, argv,
      )
    items = plan(
      args.runtime,
      args.home.expanduser(),
      skills,
      companions=companions,
      commands=commands,
      rules=rules,
    )
    # Decide each copy's files once, so the symlink check sees what is copied.
    # A linked source is refused whole, so its target is never scanned.
    copies = (
      {
        item.source: copy_list(item.source)
        for item in items
        if item.source.is_dir() and not item.source.is_symlink()
      }
      if args.copy
      else {}
    )
    preflight(items, copy=args.copy, copies=copies)
    for item in items:
      to_copy = copies.get(item.source)
      print(install_item(item, copy=args.copy, dry_run=args.dry_run, files=to_copy))
  except (InstallError, OSError, UnicodeError) as exc:
    print(f'install: {exc}', file=sys.stderr)
    return 2 if args.verify else 1
  return 0


if __name__ == '__main__':
  sys.exit(main())
