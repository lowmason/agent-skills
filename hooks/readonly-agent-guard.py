#!/usr/bin/env python3
# cc-guide: hooks.events hooks.exit-codes hooks.patterns @2.1.326
"""PreToolUse(Bash) guard enforcing the read-only agents' Bash contract.

Five agents (see READONLY_AGENTS) declare that they will not mutate the working
tree, the index, HEAD, branch state, or the worktree list. Their `tools:`
frontmatter already denies Write/Edit; nothing enforced the Bash half. This hook
does, by classifying the command and returning a `deny` decision for mutators.

Payloads without a guarded agent — the main session, `debugger`, `docs-writer`,
every built-in agent — are allowed untouched and as early as possible.

Design and rationale: specs/completed/readonly-agent-guard.md.

Runs under whatever `python3` is first on PATH (Python 3.9 on macOS system
Python), so keep this file 3.9-compatible: stdlib only, no `match`, and
annotations deferred via __future__.
"""
from __future__ import annotations

import itertools
import json
import re
import sys

# Keyed on each agent's frontmatter `name`, which is what Claude Code reports as
# the agent type — note the capital E in Explore. build/check_frontmatter.py
# imports this and asserts it against the `## Read-only contract` heading in
# agents/*.md in both directions, so drift fails the lint at commit time.
READONLY_AGENTS = frozenset({
    'code-reviewer',
    'task-reviewer',
    'security-auditor',
    'Explore',
    'test-runner',
})

# Confirmed against Claude Code 2.1.259 by the probe in hooks/README.md.
AGENT_TYPE_KEY = 'agent_type'

CONTRACT_CLAUSE = (
    'you must not mutate the working tree, the index, HEAD, branch state, '
    'or the worktree list via Bash'
)

# Like shlex, the tokenizer returns a run of unquoted punctuation as one token,
# so `);` and `)&&` are single tokens. Each run is cut into pieces: a
# parenthesis, a separator, or a redirection. A separator is any run of ;&|,
# which covers `|&`, zsh's `&|`, and `&;`, which zsh also accepts. A redirection
# starts at < or > (or &>) and keeps what follows, so `2>&1`, `>|` and `&>` stay
# whole, and it stays in its subcommand, so `git log > /tmp/f` classifies as a
# `git log`.
PUNCTUATION = frozenset('();<>|&')
PUNCTUATION_PIECE = re.compile(r'[()]|&?>[<>&|]*|<[<>&|]*|(?:[;|]|&(?!>))+')
SEPARATOR = re.compile(r'[;&|]+')

# shlex's whitespace, and the runs _tokenize reads a line in.
WHITESPACE = frozenset(' \t\r\n')
BLANKS = re.compile(r'[ \t\r\n]+')
PUNCTUATION_RUN = re.compile(r'[();<>|&]+')
PLAIN_RUN = re.compile(r'[^ \t\r\n\'"\\();<>|&]+')
DOUBLE_QUOTED_RUN = re.compile(r'[^"\\]+')


class _Token(str):
    """A word or a run of punctuation, keeping what shlex drops about it.

    `syntax`: an unquoted run of PUNCTUATION. `quoted`: some of it was quoted or
    escaped, and quoting makes a word of anything (`git branch ')'` names a
    branch). `spaced`: whitespace or the start of the line comes before it, so
    it does not touch the token on its left. `expands`: zsh may make any number
    of words of it: the `$` of an unquoted `$(…)`, whose output zsh splits, or a
    glob group `(…)` or numeric glob `<1-5>`, which becomes every file it
    matches. Other globs (`*`, `?`, `[…]`) are not marked. `glued`: for a
    group placeholder, the plain word glued to the group that it took the
    place of (`git(.)` leaves `()` carrying `git`), or None.
    """

    def __new__(cls, text, syntax=False, quoted=False, spaced=False, expands=False,
                glued=None):
        token = super().__new__(cls, text)
        token.syntax = syntax
        token.quoted = quoted
        token.spaced = spaced
        token.expands = expands
        token.glued = glued
        return token


CLOSE_PAREN = _Token(')', syntax=True)

# Unquoted, a `}` alone is syntax wherever it stands in zsh, and ends a
# subcommand as a separator does. `{` and the `]]` closing a test are syntax
# only where a command could start, and zsh runs one right after them on the
# same line (`{ rm x; }`, `if [[ -n a ]] rm x`). Anywhere else they are words:
# `git branch {` names a branch. See _split_tokens.
CLOSE_BRACE = '}'
COMMAND_POSITION_SYNTAX = frozenset({'{', ']]'})

# The words a nested group leaves in the command around it, so the next word
# cannot slide into its place. A group inside a word is a glob, and zsh makes it
# every file it matches: `git (stash)` runs `git stash` when a file named stash
# exists, so git's verb slot fails closed on one as it always did. A process
# substitution, `<(…)` or `>(…)`, is one path, never a redirection.
GROUP_WORD = _Token('()', expands=True)
PROCESS_SUBSTITUTION = _Token('<()')

# Three choices only a shell parser could make, so every line is read all eight
# ways and a denial in any reading stands. Each reading holds for a whole line,
# so a line that needs two at once, flat for one construct and nested for
# another, is misread by all eight. See _split_tokens.
READINGS = tuple(itertools.product((True, False), repeat=3))  # nest, braces, quoting

# What zsh reads as the file descriptor of the redirection after it: a single
# unquoted digit touching the operator (`2>&1`; in `2 >f` and `12>f` the digits
# are arguments), or a `{name}` before it, spaced or not, which zsh gives a new
# descriptor (`exec {fd}>f`). The name is an ASCII identifier: in the C locale
# zsh reads `{é}` as a word.
FILE_DESCRIPTOR_DIGIT = re.compile(r'[0-9]')
NAMED_FILE_DESCRIPTOR = re.compile(r'\{[A-Za-z_][A-Za-z0-9_]*\}')

# zsh's numeric glob, `<->` or `<1-5>`: the middle of the three pieces it is cut
# into. It matches files named by numbers and redirects nothing.
NUMERIC_RANGE = re.compile(r'[0-9]*-[0-9]*')

# Words that lead a subcommand without being its command: reserved words and
# zsh's precommand modifiers, `-` among them (quoted or escaped: the Bash tool's
# shell snapshot aliases a bare `-` to `cd -`). `for`, `select` and `case` are
# absent on purpose: the word after them is a name or a pattern, never a
# command, so `for rm in a` must not read as `rm`.
LEADING_KEYWORDS = frozenset({
    '!', 'if', 'then', 'elif', 'else', 'while', 'until', 'do', 'coproc',
    'noglob', 'nocorrect', 'builtin', '-',
})

# Utilities that run a command after their own options, each mapped to its
# short options that take a value. `command -v` and `-V` only describe the
# command. env's `-a` is GNU's, and its `-S` fails closed (ENV_SPLIT_STRING)
# before its value is read. `time` lists the options of the BSD and GNU
# /usr/bin/time; zsh's own `time` takes none, and there a word like `-o` is a
# command zsh cannot find, so reading it as an option hides nothing.
PREFIX_UTILITIES = {
    'command': frozenset(),
    'env': frozenset({'-C', '-P', '-S', '-a', '-u'}),
    'exec': frozenset({'-a'}),
    'nice': frozenset({'-n'}),
    'nohup': frozenset(),
    'time': frozenset({'-f', '-o'}),
}

# Their GNU long options, each mapped to whether its value can be the next word.
# getopt_long also takes any unambiguous prefix (`--ch` for `--chdir`), so every
# long option is listed, not only those with a value. An optional value
# (`--block-signal[=SIG]`) is only ever attached with `=`. An unknown or
# ambiguous option makes the utility fail before it runs anything. Checked
# against the GNU coreutils and GNU time sources on 2026-10-03.
PREFIX_UTILITY_LONG_OPTIONS = {
    'env': {
        'argv0': True, 'block-signal': False, 'chdir': True, 'debug': False,
        'default-signal': False, 'env0-from': True, 'help': False,
        'ignore-environment': False, 'ignore-signal': False,
        'list-signal-handling': False, 'null': False, 'quoting-style': True,
        'split-string': True, 'unset': True, 'version': False,
    },
    'nice': {'adjustment': True, 'help': False, 'version': False},
    'nohup': {'help': False, 'version': False},
    'time': {
        'append': False, 'format': True, 'help': False, 'output-file': True,
        'portability': False, 'quiet': False, 'verbose': False, 'version': False,
    },
}

# env's -S / --split-string re-splits its value into env's own arguments, in a
# syntax of its own: quotes, `#` comments, `\c`, `${VAR}`. Whether that value
# yields the command, part of it or nothing at all is env's reading, and
# reading it either way here has let a command past, so the option fails closed.
ENV_SPLIT_STRING = ('`env -S` re-splits a string into the command line in a syntax '
                    'of its own, which this guard cannot read, so it fails closed. '
                    'Run the command without `env -S`.')

ASSIGNMENT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*\+?=')

DENIED_COMMANDS = {
    'rm': '`rm` deletes files.',
    'mv': '`mv` moves or renames files.',
    'truncate': '`truncate` rewrites file contents in place.',
    'shred': '`shred` destroys file contents.',
    'sudo': '`sudo` escalates privileges and can mutate anything.',
}

# git's read-only vocabulary is small and enumerable, so this is an allowlist
# and anything not on it is denied — including verbs git adds in the future.
GIT_READONLY_VERBS = frozenset({
    'log', 'show', 'diff', 'diff-tree', 'status', 'grep', 'blame', 'ls-files',
    'ls-tree', 'ls-remote', 'cat-file', 'rev-parse', 'rev-list', 'describe',
    'shortlog', 'whatchanged', 'name-rev', 'merge-base', 'for-each-ref',
    'count-objects', 'verify-commit', 'check-ignore', 'check-attr', 'var',
    'help', 'version',
})

# Print-and-exit flags: allow immediately, there is no verb behind them.
GIT_INFO_FLAGS = frozenset({
    '--version', '--help', '-h', '--html-path', '--man-path', '--info-path',
})

# Global options skipped while locating the verb.
GIT_GLOBAL_FLAGS = frozenset({
    '-p', '--paginate', '-P', '--no-pager', '--bare', '--literal-pathspecs',
    '--no-literal-pathspecs', '--glob-pathspecs', '--noglob-pathspecs',
    '--icase-pathspecs', '--no-replace-objects', '--no-optional-locks',
    '--no-lazy-fetch', '--no-advice',
})
GIT_GLOBAL_WITH_VALUE = frozenset({
    '-C', '-c', '--git-dir', '--work-tree', '--namespace', '--exec-path',
    '--config-env', '--attr-source',
})

# Configuration that `-c` and `--config-env` may set. GIT_CONFIG_KEYS holds keys
# allowed with any value. GIT_CONFIG_PROGRAM_VALUES holds keys whose value names a
# program, each with the only values allowed. A key in neither denies. Keys are
# normalized by _normalize_config_key. The lists came from a sweep of the commands
# agents ran; add a key only from such evidence (hooks/README.md).
GIT_CONFIG_KEYS = frozenset({
    'color.grep', 'color.ui', 'commit.gpgsign', 'core.excludesfile', 'core.quotepath',
    'core.whitespace', 'diff.renames', 'http.lowspeedlimit', 'status.showuntrackedfiles',
    'user.email', 'user.name',
})
GIT_CONFIG_PROGRAM_VALUES = {
    'core.fsmonitor': frozenset({'false'}),
    'core.pager': frozenset({'cat'}),
}

# Assignments allowed before git, as a plain prefix or as env's operands.
# GIT_ENV_NAMES holds names allowed with any value. GIT_ENV_PROGRAM_VALUES holds
# names whose value names a program or points git at config, each with the only
# values allowed. A name in neither denies. GIT_COMMON is no git variable: scripts
# hold `git rev-parse --git-common-dir` in it. The lists came from a sweep of the
# commands agents ran; add a name only from such evidence (hooks/README.md). The
# locale names (LANG, LANGUAGE, LC_ALL and the POSIX LC_* categories) are the one
# exception: the owner allowed them without a sighting, since they set only the
# language and character handling of git's output.
GIT_ENV_NAMES = frozenset({
    'GIT_COMMON', 'GIT_COMMON_DIR', 'GIT_CONFIG_NOSYSTEM', 'GIT_DIR', 'GIT_INDEX_FILE',
    'GIT_OPTIONAL_LOCKS', 'GIT_TERMINAL_PROMPT', 'GIT_WORK_TREE', 'TZ',
    'LANG', 'LANGUAGE', 'LC_ALL', 'LC_COLLATE', 'LC_CTYPE', 'LC_MESSAGES',
    'LC_MONETARY', 'LC_NUMERIC', 'LC_TIME',
})
GIT_ENV_PROGRAM_VALUES = {
    'GIT_CONFIG_GLOBAL': frozenset({'/dev/null'}),
    'GIT_CONFIG_SYSTEM': frozenset({'/dev/null'}),
    'GIT_PAGER': frozenset({'cat'}),
    'PAGER': frozenset({'cat'}),
}

# An assignment that lasts past one command: a standalone one, or one in the
# arguments of a DECLARATION_COMMANDS word. It sets the variable for any later
# git command in the call, so it is checked as an assignment before git
# (_classify_assignment), but only for the names git reads: each GIT_* name and
# GIT_READ_NAMES. The check runs wherever such an assignment appears, whether or
# not git follows it (hooks/README.md).
DECLARATION_COMMANDS = frozenset({'export', 'typeset', 'declare', 'local', 'readonly', 'integer'})
GIT_READ_NAMES = frozenset({'PAGER', 'EDITOR', 'VISUAL', 'HOME', 'XDG_CONFIG_HOME'})

# A read-only route to what the denied verb was probably reaching for. Naming it
# lets the agent report accurately to its controller instead of retrying blind.
# Only consulted for verbs that reach the fail-closed default, so do NOT add keys
# for verbs in GIT_SUBCOMMAND_ALLOWED / GIT_FLAG_ALLOWED — those are handled
# earlier in _classify_git, and an entry here would be dead code.
GIT_ALTERNATIVES = {
    'checkout': 'To read a file at another revision use `git show <SHA>:<path>`; '
                'to compare, `git diff <SHA>..HEAD`.',
    'switch': 'To read a file at another revision use `git show <SHA>:<path>`.',
    'restore': 'To read a file at another revision use `git show <SHA>:<path>`.',
    'reset': 'To compare against another revision use `git diff <SHA>..HEAD`.',
    'clean': 'To see what is untracked use `git status --porcelain`.',
    'add': 'Nothing in a read-only review touches the index.',
    'commit': 'Nothing in a read-only review creates a commit.',
    'fetch': 'Denied deliberately, not by fall-through: a fetch part-way through a '
             'review silently changes what a later `git diff origin/main...` shows, '
             'so the artifact moves while it is being reviewed. If you need a base '
             'ref that is not local, report that to your controller so it can fetch '
             'before dispatching.',
    'pull': 'Denied deliberately, not by fall-through: `git pull` merges into HEAD. '
            'Report a missing base ref to your controller instead of fetching it '
            'yourself.',
}

# Verbs whose read-only forms are named by a subcommand: (allowed subcommands,
# whether the bare verb is itself read-only). `git stash` bare is NOT — it
# stashes the caller's uncommitted work, which is the exact damage this guard
# exists to prevent.
GIT_SUBCOMMAND_ALLOWED = {
    'stash': (frozenset({'list', 'show'}), False),
    'worktree': (frozenset({'list'}), False),
    'submodule': (frozenset({'status', 'summary'}), False),
    'notes': (frozenset({'list', 'show'}), False),
    'bisect': (frozenset({'log', 'view'}), False),
    'sparse-checkout': (frozenset({'list'}), False),
    'remote': (frozenset({'show', 'get-url'}), True),
    'reflog': (frozenset({'show'}), True),
}

# Verbs whose read-only forms are named by flags. `value_flags` take an argument,
# which must not be mistaken for a positional. A positional is allowed only
# alongside a `list_flag`, because `git branch foo` and `git tag v1` create.
# `required` (config only) means at least one of these must be present.
GIT_FLAG_ALLOWED = {
    'branch': {
        'flags': frozenset({'-l', '--list', '-a', '-r', '-v', '-vv', '--contains',
                            '--merged', '--no-merged', '--show-current',
                            '--format', '--sort'}),
        'value_flags': frozenset({'--contains', '--merged', '--no-merged',
                                  '--format', '--sort'}),
        'list_flags': frozenset({'-l', '--list'}),
        'required': frozenset(),
    },
    'tag': {
        'flags': frozenset({'-l', '--list', '--contains', '--points-at',
                            '--sort', '--format'}),
        'value_flags': frozenset({'--contains', '--points-at', '--sort',
                                  '--format'}),
        'list_flags': frozenset({'-l', '--list'}),
        'required': frozenset(),
    },
    'config': {
        'flags': frozenset({'--get', '--get-all', '--get-regexp', '--list', '-l'}),
        'value_flags': frozenset(),
        'list_flags': frozenset({'--get', '--get-all', '--get-regexp',
                                 '--list', '-l'}),
        'required': frozenset({'--get', '--get-all', '--get-regexp',
                               '--list', '-l'}),
    },
}


# Syntax the scan in _logical_lines does not model. Most opens a context with
# quoting rules of its own, which the tokenizer's flat posix model (shlex's)
# cannot follow: command and arithmetic substitution, backticks, ANSI-C strings,
# parameter expansion, arithmetic, heredocs. A backslash-newline joins lines,
# and the shell joins them in and out of quotes, so it is here too. A command
# that contains any of them is split at every newline, exactly as before
# multi-line quotes were supported, so nothing is ever joined on a misreading.
UNMODELED_SYNTAX = ('$(', '`', "$'", '${', '$[', '((', '<<', '\\\n')

SPAN_AFTER_HASH = (
    'a quoted string spans lines after an unquoted `#`, and whether that `#` '
    'starts a comment depends on the shell and the context')


def _tokenize(line):
    """Split one line into the words and punctuation runs shlex returns.

    The texts, and the errors for an unclosed quote or a trailing backslash,
    are exactly those of shlex in posix mode with punctuation_chars and
    whitespace_split and no commenters, the reading every rule here was built
    on; the tests hold the two together. Each _Token also keeps what shlex
    drops: whether it was quoted, and whether whitespace came before it.
    """
    tokens = []
    spaced = True
    i = 0
    while i < len(line):
        blanks = BLANKS.match(line, i)
        if blanks:
            spaced = True
            i = blanks.end()
            continue
        run = PUNCTUATION_RUN.match(line, i)
        if run:
            if (run.group().startswith('(') and not spaced and tokens
                    and not tokens[-1].syntax and tokens[-1].endswith('$')):
                tokens[-1].expands = True  # `$(…)`: zsh splits what it prints
            tokens.append(_Token(run.group(), syntax=True, spaced=spaced))
            i = run.end()
        else:
            word, quoted, i = _read_word(line, i)
            tokens.append(_Token(word, quoted=quoted, spaced=spaced))
        spaced = False
    return tokens


def _read_word(line, i):
    """Return the word starting at line[i], whether any of it was quoted or
    escaped, and where it ends."""
    parts = []
    quoted = False
    while i < len(line):
        plain = PLAIN_RUN.match(line, i)
        if plain:
            parts.append(plain.group())
            i = plain.end()
            continue
        char = line[i]
        if char in WHITESPACE or char in PUNCTUATION:
            break
        quoted = True
        if char == "'":  # everything up to the next one is literal
            end = line.find("'", i + 1)
            if end < 0:
                raise ValueError('No closing quotation')
            parts.append(line[i + 1:end])
            i = end + 1
        elif char == '\\':
            if i + 1 == len(line):
                raise ValueError('No escaped character')
            parts.append(line[i + 1])
            i += 2
        else:
            text, i = _read_double_quoted(line, i + 1)
            parts.append(text)
    return ''.join(parts), quoted, i


def _read_double_quoted(line, i):
    """Return the text from just inside a `"` to its close, and where it ends.

    A backslash escapes only `"` and itself; before anything else it stays.
    """
    parts = []
    while True:
        run = DOUBLE_QUOTED_RUN.match(line, i)
        if run:
            parts.append(run.group())
            i = run.end()
        if i == len(line):
            raise ValueError('No closing quotation')
        if line[i] == '"':
            return ''.join(parts), i + 1
        if i + 1 == len(line):  # the backslash ends the line
            raise ValueError('No escaped character')
        escaped = line[i + 1]
        parts.append(escaped if escaped in '"\\' else '\\' + escaped)
        i += 2


def _pieces(tokens, quoting):
    """Yield each word, and each piece of each run of punctuation.

    Blind to quoting, a word of nothing but punctuation is a run like any other.
    """
    for token in tokens:
        if token.syntax or (not quoting and token and PUNCTUATION.issuperset(token)):
            spaced = token.spaced
            for piece in PUNCTUATION_PIECE.findall(token):
                yield _Token(piece, syntax=True, spaced=spaced)
                spaced = False
        else:
            yield token


def _numeric_globs(pieces):
    """Return the pieces, with each numeric glob one word.

    zsh has no operator that runs on into a glob's `<`: `><1-1>` is `>` and the
    glob `<1-1>`, and `<<<<9-9>` a herestring of one. So an operator run glued
    to a glob ends before it, the glob is its target, and the word after the
    glob stays an argument. The glob ends at its first `>`, and the rest of that
    run is read afresh: `<1->>><1->` is two globs, with `>>` between them.
    """
    pieces = list(pieces)
    words = []
    i = 0
    while i < len(pieces):
        opening = pieces[i]
        if i + 2 < len(pieces) and _opens_a_numeric_glob(*pieces[i:i + 3]):
            middle, closing = pieces[i + 1:i + 3]
            glued = len(opening) > 1
            if glued:
                words.append(_Token(opening[:-1], syntax=True, spaced=opening.spaced))
            words.append(_Token('<' + middle + '>', spaced=opening.spaced and not glued,
                                expands=True))
            if len(closing) > 1:  # `<1-1>>f`: the glob, then a redirection
                pieces[i + 2] = _Token(closing[1:], syntax=True)
                i += 2
            else:
                i += 3
        else:
            words.append(opening)
            i += 1
    return words


def _opens_a_numeric_glob(opening, middle, closing):
    return (opening.syntax and _ends_in_a_lone_lt(opening) and not middle.syntax
            and not middle.quoted and not middle.spaced
            and NUMERIC_RANGE.fullmatch(middle) is not None and closing.syntax
            and closing.startswith('>') and not closing.spaced)


def _ends_in_a_lone_lt(run):
    """Whether zsh, taking `<<<` before `<<` before `<`, leaves a run's last `<`
    alone: `<<<1-1>` is a herestring of `1-1`, and `<<1-1>` a heredoc."""
    return (len(run) - len(run.rstrip('<'))) % 3 == 1


def _bangs_join_operators(pieces):
    """Return the pieces, with a `!` glued after `>` or `&` part of the operator,
    as zsh reads it: `>!`, `>>!` and `&>!` clobber, and `&!` disowns.

    A token is quoted if any of it is, so `!"rm"` and `"!rm"` look alike: the
    `!` joins either way, which can only cost a denial. A lone quoted `!` stays
    a word, since dropping it would make the next word the target.
    """
    words = []
    for piece in pieces:
        if (words and words[-1].syntax and words[-1].endswith(('>', '&'))
                and not piece.syntax and not piece.spaced and piece.startswith('!')):
            if piece == '!':
                if not piece.quoted:
                    continue
            else:
                piece = _Token(piece[1:], quoted=piece.quoted, expands=piece.expands)
        words.append(piece)
    return words


def _closing_parens(enclosing):
    """Yield a `)` while a group is open; each one read closes a group."""
    while enclosing:
        yield CLOSE_PAREN


def _group_word(current, paren):
    """Return the word a group opening at `paren` leaves in `current` when it
    closes, taking from `current` any word glued to it. None for `$(…)`, whose
    `$` already stands in its place, and where no command surrounds it."""
    if not current:
        return None
    before = current[-1]
    if paren.spaced:
        return GROUP_WORD
    if not before.syntax:
        if before.endswith('$'):
            return None
        current.pop()  # glued into one glob: `*(.)`, `=(…)`
        return _Token('()', expands=True, glued=before)
    if before in ('<', '>'):
        current.pop()
        if not before.spaced and current and not current[-1].syntax:
            current.pop()  # glued into one word: `2<(true)` is `2/dev/fd/11`
        return PROCESS_SUBSTITUTION
    return GROUP_WORD


def _ends_a_subcommand(piece, braces, quoting):
    if piece.syntax:
        return piece in ('(', ')') or SEPARATOR.fullmatch(piece) is not None
    if quoting and piece.quoted:
        return False
    return piece == CLOSE_BRACE or (braces and piece in COMMAND_POSITION_SYNTAX)


def _split_tokens(tokens, nest, braces, quoting):
    """Split one line's tokens into subcommands, in one of READINGS.

    Separators end a subcommand, and so do the parentheses and braces
    _ends_a_subcommand names; redirections stay in theirs. Three things here
    take a parser, so classify reads every line each way and denies if any
    reading does. Each choice holds for the whole line, so a line that needs
    both answers to one of them, in two places, is misread either way:

    `nest`: a parenthesis may open a group inside a word, where the command
    around it continues after the `)` (`$(…)`, `<(…)`, zsh's `*(.)`), or stand
    before a command (a case pattern's `(a) rm x`, `f() rm x`, zsh's `for f (a)
    rm x`). Nested, a group is a subcommand of its own, and the one it
    interrupted resumes after it with one word in its place, the word zsh
    makes of it and whatever it touches (see _group_word): an unspaced `$(…)`
    leaves its `$`, a process substitution PROCESS_SUBSTITUTION, and any other
    group GROUP_WORD. Flat, a parenthesis ends a subcommand like a separator.
    An unmatched `)` ends a subcommand either way, and a group still open at
    the end of the line closes there.

    `braces`: `{` and `]]` end a subcommand, as where a command could start, or
    are words, as among arguments (`git branch { HEAD`).

    `quoting`: a quoted word is only ever a word, as zsh reads it, or it splits
    like the syntax it spells, as a quoted `;` does once eval hands it back to
    the shell. Blind to quoting is how every command was read before quoting
    was kept.
    """
    subcommands = []
    # (subcommand a nested group interrupted, the word it leaves), innermost last
    enclosing = []
    current = []
    glued = False  # a group just closed, and a word touching it is part of its word
    pieces = _numeric_globs(_pieces(tokens, quoting))
    if quoting:
        # Blind to quoting stays the old lexing, `!` a word as bash reads it, so
        # a denial either way stands: `>! rm x` runs rm in bash, x in zsh.
        pieces = _bangs_join_operators(pieces)
    # A group still open when the line runs out closes there, as if at a `)`.
    for piece in itertools.chain(pieces, _closing_parens(enclosing)):
        if glued and not piece.syntax and not piece.spaced:
            continue  # `$(pwd)/.git`, `<(x)y`
        glued = False
        if nest and piece.syntax and piece == '(':
            enclosing.append((current, _group_word(current, piece)))
            current = []
        elif _ends_a_subcommand(piece, braces, quoting):
            if current:
                subcommands.append(current)
            current = []
            if nest and piece.syntax and piece == ')' and enclosing:
                current, word = enclosing.pop()
                if word is not None:
                    current.append(word)
                glued = bool(current)
        else:
            current.append(piece)
    if current:
        subcommands.append(current)
    return subcommands


def _logical_lines(command):
    """Split `command` at the newlines that end a shell command.

    Only unquoted newlines end one, so cutting at every newline breaks any
    quoted string that spans lines. This scan follows the tokenizer's posix
    quoting rules (shlex's), so the two agree on where every quote closes: a
    newline inside '...' or "..." stays in its word. An unterminated quote runs
    to the end of the command, where the tokenizer raises and a guarded agent
    fails closed. A command with anything in UNMODELED_SYNTAX is not scanned
    at all.

    It does not model comments. Where a `#` starts one depends on the shell and
    the context (zsh glob qualifiers, arithmetic), and a wrong guess either
    hides live code or lets a comment's apostrophe open a quote that swallows
    the lines after it. So comment text is tokenized like any other, and a
    physical line with an unquoted `#` may not end inside a quote: the scan
    raises instead.
    """
    if any(syntax in command for syntax in UNMODELED_SYNTAX):
        return command.split('\n')
    lines = []
    current = []
    quote = None
    unquoted_hash = False  # on the current physical line
    i = 0
    while i < len(command):
        char = command[i]
        if char == '\\' and quote != "'":  # nothing escapes inside single quotes
            current.append(command[i:i + 2])  # never a newline: see UNMODELED_SYNTAX
            i += 2
            continue
        if char == '\n':
            if quote is None:
                lines.append(''.join(current))
                current = []
            elif unquoted_hash:
                raise ValueError(SPAN_AFTER_HASH)
            else:
                current.append(char)
            unquoted_hash = False
        else:
            current.append(char)
            if quote is None:
                if char in '\'"':
                    quote = char
                elif char == '#':
                    unquoted_hash = True
            elif char == quote:
                quote = None
        i += 1
    lines.append(''.join(current))
    return lines


def split_subcommands(command, nest=True, braces=True, quoting=True):
    """Tokenize `command` and split it into subcommands, in one reading.

    Each logical line is tokenized on its own, because the tokenizer, like
    shlex, treats a newline as ordinary whitespace, which would otherwise fold a
    second command into the first subcommand and hide its leading token from
    classification. Raises ValueError from the scan as well as from the
    tokenizer; either way a guarded agent fails closed. The keywords pick the
    reading; see _split_tokens.
    """
    subcommands = []
    for line in _logical_lines(command):
        subcommands.extend(_split_tokens(_tokenize(line), nest, braces, quoting))
    return subcommands


def _physical_line_tokens(command, logical_lines):
    """Yield each physical line's tokens, tokenized alone.

    This is the split from before multi-line support. A line that does not
    tokenize alone, because a quote or a continuation spans it, is skipped: the
    logical lines have read it. So is a line that is also a logical line.
    """
    for line in command.split('\n'):
        if line in logical_lines:
            continue
        try:
            yield _tokenize(line)
        except ValueError:
            continue


def _sed_edits_in_place(args):
    for token in args:
        if token == '--in-place' or token.startswith('--in-place='):
            return True
        if token.startswith('-') and not token.startswith('--') and 'i' in token[1:]:
            return True
    return False


def _expands_to_words(what, danger):
    """The reason to deny when a word zsh expands could carry `danger`."""
    return ('`' + what + '` is given an unquoted substitution or glob, and zsh can '
            'make it several words, ' + danger + ', so this guard fails closed. '
            'To keep a substitution one word, quote it: "$(…)".')


def _classify_non_git(name, args):
    if name in DENIED_COMMANDS:
        return DENIED_COMMANDS[name] + ' This agent inspects; it does not modify.'
    if name == 'sed' and _sed_edits_in_place(args):
        return ('`sed -i` edits files in place; drop `-i` to write the result to '
                'stdout instead.')
    if name == 'sed' and any(arg.expands for arg in args):
        return _expands_to_words('sed', 'among them `-i`')
    return None


def _command_name(word):
    return word.rpartition('/')[2]  # `/bin/rm` runs rm


def _is_redirection(token):
    return token.syntax and token.startswith(('<', '>', '&>'))


def _names_a_file_descriptor(word, redirection):
    """Whether zsh reads `word` as the file descriptor `redirection` acts on."""
    if word.quoted or not _is_redirection(redirection):
        return False
    if FILE_DESCRIPTOR_DIGIT.fullmatch(word):
        return not redirection.spaced
    return NAMED_FILE_DESCRIPTOR.fullmatch(word) is not None


def _without_redirections(tokens):
    """Drop each redirection with its target and the file descriptor it names.

    A redirection can stand anywhere in a command and is never an argument:
    `2>/dev/null rm x` runs rm, and the `2` in `git remote -v 2>&1` is not a
    subcommand. Only what zsh reads as a file descriptor goes with it, though:
    the `5` in `git branch 5 >f` names a branch.
    """
    words = []
    i = 0
    while i < len(tokens):
        if _is_redirection(tokens[i]):
            i += 2
        elif i + 1 < len(tokens) and _names_a_file_descriptor(tokens[i], tokens[i + 1]):
            i += 3
        else:
            words.append(tokens[i])
            i += 1
    return words


def _long_option(utility, option):
    """The long option a `--option` word names, as getopt_long resolves it: its
    exact name, else the one name it is a prefix of; None if unknown or
    ambiguous."""
    name = option[2:].partition('=')[0]
    long_options = PREFIX_UTILITY_LONG_OPTIONS.get(utility, {})
    if name in long_options:
        return name
    matches = [long_name for long_name in long_options if long_name.startswith(name)]
    return matches[0] if len(matches) == 1 else None


def _takes_next_word(utility, option):
    """Whether an option word of a prefix utility takes the next word as its
    value, as getopt reads it. A long option is found by _long_option, and `=`
    attaches its value. In a cluster of short options, the first that takes a
    value takes the rest of the word, or the next word when nothing is left."""
    if option.startswith('--'):
        if '=' in option:
            return False
        name = _long_option(utility, option)
        return name is not None and PREFIX_UTILITY_LONG_OPTIONS[utility][name]
    letters = option[1:]
    for index, letter in enumerate(letters):
        if f'-{letter}' in PREFIX_UTILITIES[utility]:
            return index == len(letters) - 1
    return False


def _is_env_split_string(option):
    """Whether an option word of env is its -S / --split-string, as getopt reads
    it: in a cluster, an S that comes before any option taking the rest of the
    word as its value."""
    if option.startswith('--'):
        return _long_option('env', option) == 'split-string'
    for letter in option[1:]:
        if letter == 'S':
            return True
        if f'-{letter}' in PREFIX_UTILITIES['env']:
            return False  # the rest of the word is that option's value
    return False


def _skip_prefix_utility(words, i):
    """Return where the command run by the prefix utility at words[i] starts,
    len(words) if it runs none, or None where env's -S hides it."""
    name = _command_name(words[i])
    i += 1
    while i < len(words):
        word = words[i]
        if word == '--':
            return i + 1
        if word.startswith('-'):
            if name == 'command' and ('v' in word or 'V' in word):
                return len(words)  # it only describes the command
            if name == 'env' and _is_env_split_string(word):
                return None
            i += 2 if _takes_next_word(name, word) else 1
        elif name == 'env' and ASSIGNMENT.match(word):
            i += 1
        else:
            break
    return i


def _stop_index(words, i, known=None):
    """Return where the command starts when the walk begins at words[i]: an
    index in [i, len(words)], len(words) if there is no command, or None where
    env's -S hides it.

    The walk skips LEADING_KEYWORDS, assignments (`X=1 rm x`), and
    PREFIX_UTILITIES with their options, in any order and number: `time env
    GIT_PAGER=cat git stash` runs `git stash`.

    `known`, if given, maps each loop head the walk has passed, the position
    where it reads a word and that word, to the result, None included. A head
    already in it ends the walk with that result. The walk from a head depends
    only on that word and the words after it, and in one walk of
    _command_starts the words after it never differ, so the key settles it.
    """
    heads = []
    while i < len(words):
        if known is not None:
            head = (i, str(words[i]))
            if head in known:
                i = known[head]
                break
            heads.append(head)
        word = words[i]
        if word in LEADING_KEYWORDS or ASSIGNMENT.match(word):
            i += 1
        elif word == 'repeat':
            i += 2  # and its count
        elif _command_name(word) in PREFIX_UTILITIES:
            i = _skip_prefix_utility(words, i)
            if i is None:
                break
        else:
            break
    # `repeat`, or a prefix option missing its value, can step past the end.
    stop = None if i is None else min(i, len(words))
    if known is not None:
        known.update(dict.fromkeys(heads, stop))
    return stop


def _command_starts(words):
    """Yield the words from each place the command may start: [] where there is
    no command, None where env's -S hides it. The first is where _stop_index
    stops. The walk is _command_starts_with_prefix's."""
    for start in _command_starts_with_prefix(words):
        yield None if start is None else start[0][start[1]:]


def _command_starts_with_prefix(words):
    """Yield (seq, k) for each place the command may start, the command being
    seq[k:] and the words before it seq[:k]; None where env's -S hides it. The
    first is where _stop_index stops.

    A word the walk stops at may still only lead the command, so it is read
    both ways: as the command, and as a word the walk goes on past. The walk
    goes on past a `{`, or past each later `]]` after a `[[`, since either is
    syntax only where a command could start; past a word with an `=`, which zsh
    may take for an assignment that ASSIGNMENT does not match, or env for one
    of its operands; and, for a word that starts with `=`, from the same word
    with every leading `=` removed, unless nothing is left, since zsh expands
    `=name` to the path of the command `name`. Each matches the word's text,
    quoted or not. A group placeholder that carries a glued word is also read
    with that word in its place, since zsh may make `git(.)` the word `git`.

    Each continuation starts at a later word or shortens the word it starts
    at, so the words after the stop word never differ, and the stop word and
    its position settle the rest of the walk. So each stop word is visited
    once at its position: unbounded, a run of such words doubles the walk at
    each word.

    That bounds the candidates, not the work, so the walk also bounds its
    work. A continuation's words differ from the subcommand's only at or before
    its start, so its start position and the word there settle the rest of its
    walk, and each continuation is queued once. A `[[` row stops its scan at a
    `]]` that an earlier scan continued past: that scan also queued every later
    `]]`, or stopped at one that an earlier scan covered.
    """
    continuations = []
    queued = set()

    def queue(start, seq):
        key = (start, str(seq[start]) if start < len(seq) else None)
        if key not in queued:
            queued.add(key)
            continuations.append((start, seq))

    queue(0, list(words))
    visited = set()
    continued_past = set()  # each `]]` a `[[` row has continued past
    known = {}  # where the walk from each loop head stops (_stop_index)
    while continuations:
        start, seq = continuations.pop()
        k = _stop_index(seq, start, known)
        if k is None:
            yield None
            continue
        key = (k, str(seq[k]) if k < len(seq) else None)
        if key in visited:
            continue
        visited.add(key)
        yield seq, k
        if k == len(seq):
            continue
        stop = seq[k]
        if stop == '{':
            queue(k + 1, seq)
        if stop == '[[':
            for j in range(k + 1, len(seq)):
                if seq[j] == ']]':
                    if j in continued_past:
                        break
                    continued_past.add(j)
                    queue(j + 1, seq)
        if '=' in stop:
            queue(k + 1, seq)
        if stop.startswith('='):
            rest = stop.lstrip('=')
            if rest:
                word = _Token(rest, quoted=stop.quoted, spaced=stop.spaced,
                              expands=stop.expands)
                queue(k, seq[:k] + [word] + seq[k + 1:])
        if stop.glued is not None:
            queue(k, seq[:k] + [stop.glued] + seq[k + 1:])


def _classify_assignment(word):
    """The reason to deny an assignment `word` before git, or None. The reason
    names the variable, never the value."""
    match = ASSIGNMENT.match(word)
    name = match.group().rstrip('+=')
    if name in GIT_ENV_NAMES:
        return None
    if name in GIT_ENV_PROGRAM_VALUES:
        appends = match.group().endswith('+=')
        if not appends and word[match.end():] in GIT_ENV_PROGRAM_VALUES[name]:
            return None
        return ('`' + name + '` before git names a program or points git at '
                'config, and this value is not one the guard allows. The guard '
                'allows only listed variables and values before git; see '
                'hooks/README.md.')
    return ('`' + name + '` is not a listed variable, and the guard allows only '
            'listed variables before git; see hooks/README.md.')


def _classify_lasting_assignment(word):
    """The reason to deny an assignment `word` that lasts past one command, or
    None. Only the names git reads are checked (_classify_assignment)."""
    name = ASSIGNMENT.match(word).group().rstrip('+=')
    if not name.startswith('GIT_') and name not in GIT_READ_NAMES:
        return None
    return _classify_assignment(word)


def _classify_subcommand(tokens):
    """Classify the command at each place it may start (_command_starts); the
    first denial stands. Before git, each assignment the walk skipped must be
    a listed one (_classify_assignment). So must each lasting assignment of a
    name git reads: those the walk skipped where there is no command, and
    those in a declaration command's arguments (_classify_lasting_assignment).
    Past 64 such places it fails closed, since a long run of them would make
    the walk slow, and a hook that times out lets the call go on."""
    starts = _command_starts_with_prefix(_without_redirections(tokens))
    for count, start in enumerate(starts, 1):
        if count > 64:
            return ('A subcommand here has more than 64 places where its command '
                    'may start, more than this guard reads, so it fails closed. '
                    'Split the command into shorter ones.')
        if start is None:
            return ENV_SPLIT_STRING
        seq, k = start
        if k == len(seq):  # no command: each assignment lasts
            reason = None
            lasting = seq[:k]
        else:
            name = _command_name(seq[k])
            args = seq[k + 1:]
            if name == 'git':
                reason = _classify_git(args)
                for word in seq[:k]:
                    if reason is None and ASSIGNMENT.match(word):
                        reason = _classify_assignment(word)
            else:
                reason = _classify_non_git(name, args)
            lasting = args if name in DECLARATION_COMMANDS else []
        for word in lasting:
            if reason is None and ASSIGNMENT.match(word):
                reason = _classify_lasting_assignment(word)
        if reason is not None:
            return reason
    return None


def classify(command):
    """Return None if `command` is read-only, else a reason fragment for denial.

    git is an allowlist that fails closed on unknown verbs; non-git is a
    denylist of unambiguous mutators, so unlisted commands pass. The asymmetry
    is deliberate — read-only shell is unbounded, read-only git is not.

    Every line is split in each of READINGS (see _split_tokens), and every
    physical line is also classified on its own, the way it was before
    multi-line support. A denial in any reading stands, so whatever one reading
    gets wrong, a mutator that leads a subcommand in any of them is denied. That
    covers only what the readings differ on, and only a line one reading gets
    right as a whole. The tokens under all of them keep their quoting and
    spacing, since whatever a shared step loses, no reading can recover.
    """
    logical_lines = _logical_lines(command)
    lines = [_tokenize(line) for line in logical_lines]
    lines.extend(_physical_line_tokens(command, set(logical_lines)))
    for tokens in lines:
        for nest, braces, quoting in READINGS:
            for subcommand in _split_tokens(tokens, nest, braces, quoting):
                detail = _classify_subcommand(subcommand)
                if detail is not None:
                    return detail
    return None


def _readable_forms(verb, subcommands):
    return ' / '.join('`git ' + verb + ' ' + s + '`' for s in sorted(subcommands))


def _classify_git_subcommand_verb(verb, rest):
    allowed, bare_is_readonly = GIT_SUBCOMMAND_ALLOWED[verb]
    subcommand = None
    for token in rest:
        if not token.startswith('-'):
            subcommand = token
            break
    if subcommand is None:
        if bare_is_readonly:
            return None
        return ('bare `git ' + verb + '` mutates state; only '
                + _readable_forms(verb, allowed) + ' are read-only.')
    if subcommand in allowed:
        return None
    return ('`git ' + verb + ' ' + subcommand + '` is not a read-only form; only '
            + _readable_forms(verb, allowed) + ' are allowed.')


def _classify_git_flag_verb(verb, rest):
    """Classify a flag-keyed verb (branch / tag / config).

    Two structural notes:
    * A value flag consumes the next token, so `git branch --contains <ref>` and
      `git branch --merged <ref>` never register a positional. That is the right
      resolution for a read-only check — those arguments are commit-ish, not new
      branch names — but it does mean the positional guard below cannot fire
      alongside them.
    * For `config`, `list_flags == required`, so the positional branch is
      unreachable: anything carrying a positional has already satisfied the
      required check via the same flag set. Kept uniform with branch/tag rather
      than special-cased.
    """
    rule = GIT_FLAG_ALLOWED[verb]
    if any(token.expands for token in rest):
        return _expands_to_words('git ' + verb, 'among them a name to create or a '
                                 'flag that writes')
    seen = set()
    has_positional = False
    i = 0
    while i < len(rest):
        token = rest[i]
        if token.startswith('-'):
            name, sep, _value = token.partition('=')
            if name not in rule['flags']:
                return ('`git ' + verb + ' ' + token + '` is not one of the '
                        'read-only forms of `git ' + verb + '`.')
            seen.add(name)
            i += 1 if sep else (2 if name in rule['value_flags'] else 1)
            continue
        has_positional = True
        i += 1
    if rule['required'] and not (seen & rule['required']):
        return ('`git ' + verb + '` is read-only only in its query forms ('
                + ', '.join('`' + f + '`' for f in sorted(rule['required']))
                + '); any other form writes.')
    if has_positional and not (seen & rule['list_flags']):
        return ('`git ' + verb + '` with a bare argument creates or moves a '
                + verb + '; use `git ' + verb + ' --list` to read.')
    return None


def _normalize_config_key(key):
    """The key as git compares it: section and name in lower case, subsection kept."""
    section, _, rest = key.partition('.')
    if not rest:
        return None
    subsection, dot, name = rest.rpartition('.')
    if not dot:
        return section.lower() + '.' + rest.lower()
    return section.lower() + '.' + subsection + '.' + name.lower()


def _classify_config(text, value_hidden):
    """The reason to deny `key[=value]` set by `-c` or `--config-env`, or None.

    With `value_hidden` (`--config-env`) the value is an environment variable's,
    which this guard cannot see. The reason names the key, never the value.
    git ends a `-c` key at the first `=`, but a `--config-env` name at the last,
    since the variable's name may not hold one.
    """
    if value_hidden and '=' in text:
        key, equals, value = text.rpartition('=')
    else:
        key, equals, value = text.partition('=')
    normalized = _normalize_config_key(key)
    if normalized in GIT_CONFIG_KEYS:
        return None
    if normalized in GIT_CONFIG_PROGRAM_VALUES:
        if value_hidden:
            return ('`' + key + '` names a program, and `--config-env` hides its '
                    'value, so this guard fails closed. The guard allows only '
                    'listed config keys and values; see hooks/README.md.')
        if equals and value in GIT_CONFIG_PROGRAM_VALUES[normalized]:
            return None
        return ('`' + key + '` names a program, and this value is not one the '
                'guard allows. The guard allows only listed config keys and '
                'values; see hooks/README.md.')
    return ('`' + key + '` is not a listed config key, and the guard allows only '
            'listed config keys; see hooks/README.md.')


def _locate_git_verb(args):
    """Return (index of the verb, None), or (None, reason) if we should stop.

    A reason of '' means "allow, there is no verb" — bare `git` or an info flag.
    An unknown leading option denies rather than being treated as a verb, so
    `git --wat log` cannot slip a verb past the scan. So does an option whose
    value is missing: whichever reading cut the command there, git's verb lies
    past the cut. Bare `--exec-path` takes no value; it prints and exits. And so
    does a value zsh may make several words, the next of them git's verb.
    """
    i = 0
    while i < len(args):
        token = args[i]
        if token in GIT_INFO_FLAGS:
            return None, ''
        if token in GIT_GLOBAL_FLAGS:
            i += 1
            continue
        if token in GIT_GLOBAL_WITH_VALUE and token != '--exec-path':
            if i + 1 == len(args):
                return None, ('`git ' + token + '` has no value here, so this guard '
                              'cannot see the verb git would run, and it fails '
                              'closed.')
            if args[i + 1].expands:
                return None, _expands_to_words('git ' + token, 'the next of them '
                                               "git's verb")
            if token in ('-c', '--config-env'):
                reason = _classify_config(args[i + 1], token == '--config-env')
                if reason:
                    return None, reason
            i += 2  # the option's value is the next token
            continue
        if token == '--exec-path':
            i += 2  # prints and exits, whatever follows
            continue
        if '=' in token and token.partition('=')[0] in GIT_GLOBAL_WITH_VALUE:
            option, _, value = token.partition('=')
            if token.expands:
                return None, _expands_to_words(option + '=',
                                               "the next of them git's verb")
            if option == '--exec-path':
                return None, ('`git --exec-path=` sets the directory git runs its '
                              'helper programs from, so this guard denies it. Bare '
                              '`--exec-path` stays allowed; see hooks/README.md.')
            if option in ('-c', '--config-env'):
                reason = _classify_config(value, option == '--config-env')
                if reason:
                    return None, reason
            i += 1
            continue
        if token.startswith('-'):
            return None, ('`git ' + token + '` is not a recognized read-only git '
                          'global option, and this guard fails closed on options '
                          'it cannot account for.')
        return i, None
    return None, ''  # ran out of tokens: bare `git`, which only prints usage


def _classify_git(args):
    index, reason = _locate_git_verb(args)
    if index is None:
        return reason or None
    verb = args[index]
    rest = args[index + 1:]
    if verb in GIT_READONLY_VERBS:
        return None
    if verb in GIT_SUBCOMMAND_ALLOWED:
        return _classify_git_subcommand_verb(verb, rest)
    if verb in GIT_FLAG_ALLOWED:
        return _classify_git_flag_verb(verb, rest)
    alternative = GIT_ALTERNATIVES.get(verb)
    if alternative:
        return '`git ' + verb + '` is denied by the read-only allowlist. ' + alternative
    return ('`git ' + verb + '` is not on the read-only allowlist — it either mutates '
            'git state or is unrecognized, and this guard fails closed on both.')


def build_denial(agent, command, detail):
    reason = (
        'readonly-agent-guard: the ' + agent + ' agent is read-only on this '
        'checkout — ' + CONTRACT_CLAUSE + '. Denied: ' + repr(command) + '. '
        + detail + ' Report this to your controller rather than retrying with a '
        'variant.'
    )
    return {'hookSpecificOutput': {
        'hookEventName': 'PreToolUse',
        'permissionDecision': 'deny',
        'permissionDecisionReason': reason,
    }}


def main():
    """Always exit 0. A denial is a JSON decision on stdout, not an exit code.

    Fail open before we have identified a guarded agent, fail closed after. A
    uniform posture is wrong in both directions: fail-closed everywhere means one
    malformed payload blocks Bash in every project on this machine, and
    fail-open everywhere means the guard stops guarding exactly when its input
    gets unusual.
    """
    try:
        payload = json.loads(sys.stdin.read())
    except Exception:
        return 0
    if not isinstance(payload, dict):
        return 0

    agent = payload.get(AGENT_TYPE_KEY)
    if not isinstance(agent, str) or agent not in READONLY_AGENTS:
        return 0  # main session, debugger/docs-writer, every built-in agent

    tool_input = payload.get('tool_input')
    command = tool_input.get('command') if isinstance(tool_input, dict) else None
    if not isinstance(command, str) or not command.strip():
        return 0  # no command to classify; there is nothing here to mutate with

    try:
        detail = classify(command)
    except Exception as exc:  # identified agent: fail closed
        detail = ('the guard could not classify this command ('
                  + type(exc).__name__ + ': ' + str(exc) + '), and it fails '
                  'closed for read-only agents.')
    if detail is None:
        return 0

    print(json.dumps(build_denial(agent, command, detail)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
