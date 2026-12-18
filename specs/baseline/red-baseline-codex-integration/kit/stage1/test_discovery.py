"""Exercise the projection with synthetic data only."""

import hashlib
import json
import tomllib

import pytest


@pytest.fixture
def packet(tmp_path):
    root = tmp_path / 'packet'
    (root / 'candidate').mkdir(parents=True)
    for filename in ('SKILL.md', 'code-reviewer.md', 'codex-review.md',
                     'pr-lifecycle.md', 'write-with-asd-ste100.md'):
        (root / 'candidate' / filename).write_bytes(filename.encode())
    (root / 'operator').write_text('private')
    for client in ('claude', 'codex'):
        skills = '.agents/skills' if client == 'codex' else '.claude/skills'
        agent = ('.codex/agents/explore.toml', 'explore') if client == 'codex' else (
            '.claude/agents/explore.md', 'Explore')
        command = f'{skills}/deferred' if client == 'codex' else '.claude/commands/deferred.md'
        rows = [[*agent, 'inventory only'], [command, 'deferred', 'manual'],
                [f'{skills}/other', 'other', 'quote " and\n---\nhooks: []'],
                [f'{skills}/requesting-code-review', 'requesting-code-review', 'review']]
        (root / f'{client}-discovery.json').write_text(json.dumps(rows))
    return root


def approve(packet, monkeypatch):
    manifest = packet / 'SHA256SUMS'
    manifest.write_text(''.join(
        f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(packet)}\n'
        for path in packet.rglob('*') if path.is_file() and path != manifest
    ))
    import discovery
    monkeypatch.setattr(discovery, 'APPROVED', hashlib.sha256(manifest.read_bytes()).hexdigest())
    return discovery.project


@pytest.mark.parametrize('client', ['claude', 'codex'])
def test_projection(packet, tmp_path, monkeypatch, client):
    home = tmp_path / 'home'
    approve(packet, monkeypatch)(packet, client, home)
    assert home.stat().st_mode & 0o777 == 0o700
    inventory = tmp_path / 'home.inventory/agents.toml'
    assert tomllib.loads(inventory.read_text())['agents'][0]['description'] == 'inventory only'
    skills = home / ('.agents/skills' if client == 'codex' else '.claude/skills')
    review = skills / 'requesting-code-review'
    assert (review / 'SKILL.md').read_bytes().split(b'\n---\n')[1] == b'SKILL.md'
    for ref in ('code-reviewer.md', 'codex-review.md'):
        assert (review / ref).read_bytes() == ref.encode()
    other = skills / 'other/SKILL.md'
    assert other.read_text().splitlines() == [
        '---', 'name: "other"', 'description: ' + json.dumps('quote " and\n---\nhooks: []'), '---']
    expected = {other, review / 'SKILL.md', review / 'code-reviewer.md', review / 'codex-review.md'}
    if client == 'codex':
        policy = skills / 'deferred/agents/openai.yaml'
        assert policy.read_text() == 'policy:\n  allow_implicit_invocation: false\n'
        expected.update([policy, skills / 'deferred/SKILL.md'])
    else:
        command = home / '.claude/commands/deferred.md'
        assert 'disable-model-invocation: true' in command.read_text().splitlines()
        expected.add(command)
        for rule in ('pr-lifecycle.md', 'write-with-asd-ste100.md'):
            path = home / '.claude/rules' / rule
            assert path.read_bytes() == rule.encode()
            expected.add(path)
    assert {p for p in home.rglob('*') if p.is_file()} == expected


@pytest.mark.parametrize('change', ['manifest', 'body', 'link', 'path', 'home', 'inventory'])
def test_refusal(packet, tmp_path, monkeypatch, change):
    home = tmp_path / 'home'
    if change == 'path':
        data = packet / 'codex-discovery.json'
        data.write_text(data.read_text().replace('skills/other', 'skills/../../other'))
    project = approve(packet, monkeypatch)
    body = packet / 'candidate/SKILL.md'
    if change == 'manifest':
        (packet / 'SHA256SUMS').write_text('')
    elif change == 'body':
        body.write_text('tamper')
    elif change == 'link':
        body.rename(tmp_path / 'original')
        body.symlink_to(tmp_path / 'original')
    elif change == 'home':
        home.mkdir()
    elif change == 'inventory':
        (tmp_path / 'home.inventory').mkdir()
    with pytest.raises((ValueError, OSError)):
        project(packet, 'codex', home)
    assert not list(home.rglob('*'))
    assert not list((tmp_path / 'home.inventory').rglob('*'))


@pytest.mark.parametrize('client', ['claude', 'codex'])
def test_parallel_dispatch_skill_requires_explicit_invocation(packet, tmp_path, monkeypatch, client):
    home = tmp_path / 'home'
    metadata = packet / f'{client}-discovery.json'
    rows = json.loads(metadata.read_text())
    skills = '.agents/skills' if client == 'codex' else '.claude/skills'
    name = 'dispatching-parallel-agents'
    rows.append([f'{skills}/{name}', name, 'manual skill'])
    metadata.write_text(json.dumps(rows))
    approve(packet, monkeypatch)(packet, client, home)
    skill = home / skills / name
    if client == 'codex':
        policy = skill / 'agents/openai.yaml'
        assert policy.is_file()
        assert policy.read_text() == 'policy:\n  allow_implicit_invocation: false\n'
    else:
        assert 'disable-model-invocation: true' in (skill / 'SKILL.md').read_text().splitlines()
        assert not (home / f'.claude/commands/{name}.md').exists()
