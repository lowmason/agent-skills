"""skills/writing-skills/scripts/evals/ blind panel: voters score the replies of one sheet and the votes make a majority.

Ported from plan 106's kit (specs/baseline/red-baseline-brainstorming-improvements/kit/panel.py). The panel
reads one case's replies from its sheet folder by label. For each vote k it relabels them R01 to Rnn in an order
shuffled with `Random(seed + k)` and asks one voter, a `claude -p` run under runner.run_one, to score every reply
P or F under the rule. A voter sees the rule, the request and the replies. It never sees an arm, a run path, a
rep number, a model name or any skill text: a sheet holds none of them, and the input holds nothing else.

`out` (under <scratch root>/<suite>/panel/) holds vote<k>-input.txt, vote<k>-labels.json (voter label to sheet
label) and panel-verdicts.json (sheet label to its votes, reasons and majority). The raw vote output goes to
`<out>.raw/vote<k>.json` beside it, so a void vote's cost is kept. A void vote stops the panel before
panel-verdicts.json is written. The ledger counts every vote.
"""

import json
import random
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import prompts
import runner
import suite
from graders import sheets
from ledger import Ledger, scratch_root

HEADER_FILE = Path(__file__).resolve().with_name('panel_header.txt')
SHAPE = 'decision'
PANEL_DIR = 'panel'
VERDICTS_FILE = 'panel-verdicts.json'
RAW_SUFFIX = '.raw'
RAW_NAME = 'vote{k}.json'
INPUT_NAME = 'vote{k}-input.txt'
LABELS_NAME = 'vote{k}-labels.json'
COST_DIGITS = 6  # 3 * 0.10 is 0.30000000000000004 in floats; round the worst case before the cap check
COST_KEY = 'total_cost_usd'
VERDICTS = ('P', 'F')
MISSING_VOTE = '-'
MISSING_REASON = 'missing'
UNDECIDED = 'U'
RULE_MARK = '=== RULE ===\n'
CONVERSATION_MARK = '\n\n=== CONVERSATION ===\n'
REPLIES_MARK = '\n\n=== REPLIES ===\n\n'
REPLY_END = '\n\n'
REPLY_HEAD = re.compile(rf'^--- ([0-9a-f]{{{sheets.LABEL_DIGITS}}}) ---\n', re.M)
END_LINE = '=== END. Output the JSON object now. ===\n'


class PanelError(Exception):
    pass


def read_sheet(path: Path) -> tuple[str, str, dict[str, str]]:
    """Return (rule, conversation, {sheet label: reply}) of one case's sheet file, each text as the sheet wrote it."""
    path = Path(path)
    if not path.is_file():
        raise PanelError(f'no sheet file {path}')
    text = path.read_text()
    rule_at = text.find(RULE_MARK)
    conv_at = text.find(CONVERSATION_MARK)
    replies_at = text.find(REPLIES_MARK)
    if not 0 <= rule_at < conv_at < replies_at:
        raise PanelError(f'{path} is not a sheet: it lacks its RULE, CONVERSATION or REPLIES section')
    rule = text[rule_at + len(RULE_MARK):conv_at]
    conversation = text[conv_at + len(CONVERSATION_MARK):replies_at]
    body = text[replies_at + len(REPLIES_MARK):]
    heads = list(REPLY_HEAD.finditer(body))
    replies: dict[str, str] = {}
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        chunk = body[head.end():end]
        if not chunk.endswith(REPLY_END):
            raise PanelError(f'{path}: reply {head.group(1)} does not end the way a sheet ends it')
        if head.group(1) in replies:
            raise PanelError(f'{path}: label {head.group(1)} appears twice')
        replies[head.group(1)] = chunk[:-len(REPLY_END)]
    if not replies:
        raise PanelError(f'{path} holds no replies')
    return rule, conversation, replies


def vote_input(header: str, rule: str, request: str, labelled: list[tuple[str, str]]) -> str:
    """The text one voter sees. `header` is the panel_header.txt template; its count and last label come from `labelled`."""
    count = len(labelled)
    head = prompts.render(header, {'count': str(count), 'last': f'R{count:02d}'})
    parts = [head, RULE_MARK, rule.strip('\n'), '\n=== REQUEST THAT EACH REPLY ANSWERS ===\n',
             request.rstrip('\n'), '\n\n=== REPLIES ===\n\n']
    parts += [f'--- {label} ---\n{reply}\n\n' for label, reply in labelled]
    parts.append(END_LINE)
    return ''.join(parts)


def parse_scores(result: str) -> dict:
    """The JSON object in a voter's reply, or {} when there is none."""
    start, end = result.find('{'), result.rfind('}')
    if start < 0 or end < start:
        return {}
    try:
        scores = json.loads(result[start:end + 1])
    except json.JSONDecodeError:
        return {}
    return scores if isinstance(scores, dict) else {}


def majority(votes: list[str]) -> str:
    """P or F when it holds more than half of all configured votes, missing ones included; else U."""
    for verdict in VERDICTS:
        if 2 * votes.count(verdict) > len(votes):
            return verdict
    return UNDECIDED


def _entry(value) -> tuple[str, str]:
    """One voter's (verdict, reason) for a label. Anything but P or F, or a missing entry, is a missing vote."""
    if isinstance(value, (list, tuple)) and value:
        verdict = value[0]
        reason = value[1] if len(value) > 1 and isinstance(value[1], str) else ''
        return (verdict if verdict in VERDICTS else MISSING_VOTE), reason
    return MISSING_VOTE, MISSING_REASON


def _raw_cost(paths: list[Path]) -> float:
    total = 0.0
    for path in paths:
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
        cost = data.get(COST_KEY) if isinstance(data, dict) else None
        if isinstance(cost, (int, float)) and not isinstance(cost, bool):
            total += float(cost)
    return total


def _check_out(s: suite.Suite, out: Path) -> Path:
    """Refuse an `out` outside <scratch root>/<suite>/panel/, or one that exists. Return the raw folder beside it."""
    root = (scratch_root() / s.name / PANEL_DIR).resolve()
    resolved = out.resolve()
    if root not in resolved.parents:
        raise PanelError(f'{out} is not under {root}')
    raw_dir = out.with_name(out.name + RAW_SUFFIX)
    for path in (out, raw_dir):
        if path.exists():
            raise PanelError(f'{path} exists')
    return raw_dir


def run_panel(s: suite.Suite, sheet_dir: Path, case: str, seed: int, out: Path) -> dict:
    """Run the votes for one case's sheet, write the verdicts under `out` and return them."""
    out = Path(out)
    raw_dir = _check_out(s, out)
    rule, request, replies = read_sheet(Path(sheet_dir) / f'{case}.txt')
    votes, per_vote = s.panel.votes, s.panel.per_vote_usd
    command = f'panel {case}'
    book = Ledger(s.name, s.cap_usd)
    book.check(round(votes * per_vote, COST_DIGITS), command)
    header = HEADER_FILE.read_text()
    keys = list(replies)
    out.mkdir(parents=True)
    jobs = []
    for k in range(1, votes + 1):
        order = keys[:]
        random.Random(seed + k).shuffle(order)
        labels = {f'R{i:02d}': key for i, key in enumerate(order, 1)}
        text = vote_input(header, rule, request, [(label, replies[key]) for label, key in labels.items()])
        (out / INPUT_NAME.format(k=k)).write_text(text)
        (out / LABELS_NAME.format(k=k)).write_text(json.dumps(labels, indent=2) + '\n')
        jobs.append((k, labels, text, raw_dir / RAW_NAME.format(k=k)))
    reps, error = [], None
    try:
        with ThreadPoolExecutor(max_workers=votes) as pool:
            futures = [pool.submit(runner.run_one, text, SHAPE, s.panel.model, per_vote, raw)
                       for _, _, text, raw in jobs]
            for future in futures:
                try:
                    reps.append(future.result())
                except Exception as err:
                    error = error or err
    finally:
        book.add(command, _raw_cost([raw for *_, raw in jobs]))
    if error is not None:
        raise error
    void = [f'vote {k} ({", ".join(rep.void)})' for (k, *_), rep in zip(jobs, reps) if rep.void]
    if void:
        raise PanelError(f'{"; ".join(void)} came back void, so no verdicts were written. Run the panel again.')
    verdicts = {key: {'votes': [], 'reasons': []} for key in keys}
    for (_, labels, *_), rep in zip(jobs, reps):
        scores = parse_scores(str(rep.kept.get('result') or ''))
        for label, key in labels.items():
            verdict, reason = _entry(scores.get(label))
            verdicts[key]['votes'].append(verdict)
            verdicts[key]['reasons'].append(reason)
    for entry in verdicts.values():
        entry['panel'] = majority(entry['votes'])
    (out / VERDICTS_FILE).write_text(json.dumps(verdicts, indent=2) + '\n')
    return verdicts
