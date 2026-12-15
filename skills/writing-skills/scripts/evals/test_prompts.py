"""skills/writing-skills/scripts/evals/ prompts tests: frame rendering, the reads block and the body strip rules."""

import pytest

import arms
import prompts
import suite

SKILL_MD = '---\nname: demo\n---\n\n\nBody line\n\n'
READ = 'references/context-checkpoints.md'


def _setup(tmp_path, make_suite, frame=None, reads=None, conversation=None, skill_md=SKILL_MD, read_text='read text\n\n', drop_reads=False):
    d = make_suite(tmp_path)
    if frame is not None:
        (d / 'frame.txt').write_text(frame)
    if reads is not None:
        (d / 'reads.txt').write_text(reads)
    if conversation is not None:
        (d / 'cases/K1/conversation.txt').write_text(conversation)
    if drop_reads:
        text = (d / 'suite.toml').read_text().replace("reads = ['references/context-checkpoints.md']\n", '')
        (d / 'suite.toml').write_text(text)
    s = suite.load(d)
    files = {'SKILL.md': skill_md, READ: read_text}
    return s, s.cases[0], arms.ArmText('control', 'abc', files)


def test_placeholders_in_values_stay_literal():
    out = prompts.render('A{body}B{conversation}C', {'body': '{conversation}', 'conversation': '{x}'})
    assert out == 'A{conversation}B{x}C'


def test_render_leaves_other_braces_and_unknown_names():
    out = prompts.render('{body} {other} {} {{body}}', {'body': 'X'})
    assert out == 'X {other} {} {X}'


def test_no_reads_gives_an_empty_block(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite, frame='</skill>\n{reads}\nBelow {body}', drop_reads=True)
    assert prompts.build(s, case, arm) == '</skill>\n\nBelow Body line'


def test_reads_block_has_blank_line_intro_and_wrapper(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite, frame='[{reads}]', reads='Intro one\nIntro two\n<f {path}>\n{text}\n</f>\n')
    assert prompts.build(s, case, arm) == f'[\nIntro one\nIntro two\n<f {READ}>\nread text\n</f>\n]'


def test_intro_wrapper_split_is_at_the_first_path_line(tmp_path, make_suite):
    reads = 'Intro mentions nothing\n{path} first\n{path} second {text}\n'
    s, case, arm = _setup(tmp_path, make_suite, frame='{reads}', reads=reads)
    assert prompts.build(s, case, arm) == f'\nIntro mentions nothing\n{READ} first\n{READ} second read text\n'


def test_reads_without_a_path_line_are_refused(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite, reads='Intro only\n{text}\n')
    with pytest.raises(prompts.PromptError, match='no line holding'):
        prompts.build(s, case, arm)


def test_several_reads_repeat_the_wrapper_in_order(tmp_path, make_suite):
    d = make_suite(tmp_path)
    (d / 'frame.txt').write_text('{reads}')
    (d / 'reads.txt').write_text('I\n<{path}>{text}</>\n')
    toml = (d / 'suite.toml').read_text().replace("reads = ['references/context-checkpoints.md']", "reads = ['references/b.md', 'references/a.md']")
    (d / 'suite.toml').write_text(toml)
    s = suite.load(d)
    arm = arms.ArmText('control', 'abc', {'SKILL.md': SKILL_MD, 'references/a.md': '\nA\n', 'references/b.md': 'B'})
    assert prompts.build(s, s.cases[0], arm) == '\nI\n<references/b.md>B</>\n<references/a.md>A</>\n'


def test_a_read_missing_from_the_arm_is_refused(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite)
    arm.files.pop(READ)
    with pytest.raises(prompts.PromptError, match='no file references/context-checkpoints.md'):
        prompts.build(s, case, arm)


def test_braces_in_body_conversation_and_reads_stay_literal(tmp_path, make_suite):
    skill_md = '---\nname: x\n---\nuse {conversation} and {reads} and {path}\n'
    s, case, arm = _setup(
        tmp_path, make_suite, frame='{body}|{conversation}|{reads}', conversation='say {body} {text}\n',
        reads='I\n{path}:{text}\n', skill_md=skill_md, read_text='{path} {body}',
    )
    out = prompts.build(s, case, arm)
    assert out == f'use {{conversation}} and {{reads}} and {{path}}|say {{body}} {{text}}|\nI\n{READ}:{{path}} {{body}}\n'


def test_strip_rules_body_conversation_and_read_text(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite, frame='<{body}><{conversation}>', conversation='\n  spaced  \n\n', drop_reads=True)
    assert prompts.build(s, case, arm) == '<Body line><spaced>'


def test_body_of_keeps_the_text_after_the_first_closing_line():
    assert prompts.body_of('---\na: b\n---\nx\n---\ny\n') == 'x\n---\ny\n'


def test_body_of_refuses_text_without_frontmatter():
    with pytest.raises(prompts.PromptError, match='no frontmatter'):
        prompts.body_of('# Title\nbody\n')


def test_body_of_refuses_frontmatter_without_a_closing_line():
    with pytest.raises(prompts.PromptError, match='no closing'):
        prompts.body_of('---\nname: x\nbody\n')


def test_build_refuses_an_arm_without_skill_md(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite)
    arm.files.pop('SKILL.md')
    with pytest.raises(prompts.PromptError, match='no file SKILL.md'):
        prompts.build(s, case, arm)


def test_frame_and_wrapper_keep_names_that_belong_to_the_other_template(tmp_path, make_suite):
    s, case, arm = _setup(tmp_path, make_suite, frame='{path} {text} {body}\n{reads}', reads='I\n{path} {body} {conversation} {text}\n')
    out = prompts.build(s, case, arm)
    assert out == f'{{path}} {{text}} Body line\n\nI\n{READ} {{body}} {{conversation}} read text\n'
