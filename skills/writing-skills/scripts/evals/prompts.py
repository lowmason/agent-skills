"""skills/writing-skills/scripts/evals/ prompt builder: joins frame, skill body, conversation and reads into one prompt."""

import re
from pathlib import Path

from arms import ArmText
from suite import Case, Suite

FRONTMATTER_OPEN = '---\n'
FRONTMATTER_CLOSE = '\n---\n'
SKILL_FILE = 'SKILL.md'
PATH_PLACEHOLDER = '{path}'
FRAME_NAMES = ('body', 'conversation', 'reads')
WRAPPER_NAMES = ('path', 'text')


class PromptError(Exception):
    pass


def body_of(skill_md: str) -> str:
    if not skill_md.startswith(FRONTMATTER_OPEN):
        raise PromptError('SKILL.md has no frontmatter')
    end = skill_md.find(FRONTMATTER_CLOSE, len(FRONTMATTER_OPEN))
    if end < 0:
        raise PromptError('SKILL.md frontmatter has no closing line')
    return skill_md[end + len(FRONTMATTER_CLOSE):]


def render(template: str, values: dict[str, str]) -> str:
    pattern = re.compile('\\{(' + '|'.join(re.escape(name) for name in values) + ')\\}')
    return pattern.sub(lambda match: values[match.group(1)], template)


def _split_reads(reads_text: str) -> tuple[str, str]:
    offset = 0
    for line in reads_text.splitlines(keepends=True):
        if PATH_PLACEHOLDER in line:
            return reads_text[:offset], reads_text[offset:]
        offset += len(line)
    raise PromptError(f'reads.txt has no line holding {PATH_PLACEHOLDER}')


def _reads_block(s: Suite, case: Case, arm: ArmText) -> str:
    if not case.reads:
        return ''
    intro, wrapper = _split_reads((s.dir / 'reads.txt').read_text())
    parts = []
    for path in case.reads:
        if path not in arm.files:
            raise PromptError(f'arm {arm.arm} has no file {path}')
        parts.append(render(wrapper, {'path': path, 'text': arm.files[path].strip('\n')}))
    return '\n' + intro + ''.join(parts)


def build(s: Suite, case: Case, arm: ArmText) -> str:
    if SKILL_FILE not in arm.files:
        raise PromptError(f'arm {arm.arm} has no file {SKILL_FILE}')
    frame = Path(case.frame).read_text()
    values = {
        'body': body_of(arm.files[SKILL_FILE]).strip('\n'),
        'conversation': Path(case.conversation).read_text().strip(),
        'reads': _reads_block(s, case, arm),
    }
    return render(frame, values)
