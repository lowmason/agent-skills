"""Stage H offline projection. Use private, quiescent input and output parents.

Only selected files are verified and consumed. Agent metadata lives in a
sibling inventory, so active agent discovery is deliberately absent. Empty
skills and commands approximate discovery only. This does not sandbox a
client, disable its built-in workers or establish any live client behavior.
Discard both directories on failure or after use.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re

APPROVED = 'fba4d91d7a00552a94d24c3b5fb0943fb01655ec4e20d5718a56b09e1cc0770b'
MANUAL_COMMANDS = {'deferred', 'fix-issue', 'license-audit'}
MANUAL_SKILLS = {'dispatching-parallel-agents'}
REVIEW = 'requesting-code-review'


def checked(path, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError('expected a regular unlinked file')
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError('unapproved content')
    return content


def plain_path(path):
    if '..' in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError('links and parent traversal are forbidden')


def projection(packet, client):
    manifest = checked(packet / 'SHA256SUMS', APPROVED)
    hashes = {name: digest for digest, name in (
        line.split('  ', 1) for line in manifest.decode().splitlines()
    )}

    def read(name):
        return checked(packet / name, hashes[name])

    codex = client == 'codex'
    skills = Path('.agents/skills' if codex else '.claude/skills')
    files = {}
    inventory = []
    for source, name, description in json.loads(read(f'{client}-discovery.json')):
        if not re.fullmatch('[a-zA-Z0-9-]+', name) or not isinstance(description, str):
            raise ValueError('invalid metadata')
        agent = f'.codex/agents/{name}.toml' if codex else f'.claude/agents/{name.lower()}.md'
        header = f'name: {json.dumps(name)}\ndescription: {json.dumps(description, ensure_ascii=False)}\n'
        if source == agent:
            inventory.append(f'[[agents]]\nname = {json.dumps(name)}\n'
                             f'description = {json.dumps(description, ensure_ascii=False)}\n')
        elif not codex and name in MANUAL_COMMANDS and source == f'.claude/commands/{name}.md':
            files[Path(source)] = f'---\n{header}disable-model-invocation: true\n---\n'.encode()
        elif source == str(skills / name):
            directory = skills / name
            if not codex and name in MANUAL_SKILLS:
                header += 'disable-model-invocation: true\n'
            body = read('candidate/SKILL.md') if name == REVIEW else b''
            files[directory / 'SKILL.md'] = f'---\n{header}---\n'.encode() + body
            if codex and name in MANUAL_COMMANDS | MANUAL_SKILLS:
                files[directory / 'agents/openai.yaml'] = b'policy:\n  allow_implicit_invocation: false\n'
        else:
            raise ValueError('unexpected discovery location')

    for ref in ('code-reviewer.md', 'codex-review.md'):
        files[skills / REVIEW / ref] = read(f'candidate/{ref}')
    if not codex:
        for rule in ('pr-lifecycle.md', 'write-with-asd-ste100.md'):
            files[Path('.claude/rules') / rule] = read(f'candidate/{rule}')
    return files, '\n'.join(inventory)


def project(packet, client, home):
    if client not in ('codex', 'claude'):
        raise ValueError('unknown client')
    inventory = home.with_name(home.name + '.inventory')
    for path in (packet, packet / 'candidate', home, inventory):
        plain_path(path)
    if home.exists() or inventory.exists() or packet in home.parents:
        raise ValueError('use a new home outside the packet')
    files, agents = projection(packet, client)
    home.mkdir(mode=0o700)
    inventory.mkdir(mode=0o700)
    (inventory / 'agents.toml').write_text(agents, encoding='utf-8')
    for relative, content in files.items():
        target = home / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', type=Path)
    parser.add_argument('client', choices=['claude', 'codex'])
    parser.add_argument('home', type=Path)
    args = parser.parse_args()
    project(args.packet.absolute(), args.client, args.home.absolute())
