'''Check the identity scrub at no cost, on synthetic text built in memory.

Usage, from the repository root:
  uv run python <kit>/check_scrub.py
It builds three texts from the forms that kit_identity.py reads (each address, each local part,
each full name, each name part and $USER):
- replace: each form in three cases (as read, lower, upper) between ordinary words and marks. The
  scrub must give each its token, with the text around it unchanged, and leave no form.
- keep: each form that holds no other form, with a letter before it and with a digit after it.
  There it is part of a longer word, and the scrub must change nothing.
- ordinary: a few lines of code and report text with no form. The scrub must change nothing.
- keys: a synthetic rep JSON with origin, session_id, uuid and credential_expires_at at the top
  level and nested, and a run directory in both its /tmp and /private/tmp forms. scrub_rep.py
  must drop every such key, flag the non-null origin and the result_index, and leave no run path.
It prints only counts and PASS or FAIL, never a value, and writes no file.
Copied from plan 97's review kit (specs/baseline/red-baseline-change-reverted-mutant/review-kit/),
with the keys check added for plan 120. Plan 120's review kit copies the SDD kit's file and names its
own run prefix (review120-rep-).
'''
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_identity  # noqa: E402
import scrub_rep  # noqa: E402

ORDINARY = ('def reorder_needed(level: int, threshold: int) -> bool:\n'
            '    return level <= threshold  # stock, slug, 3KB\n'
            'Status: DONE_WITH_CONCERNS; mutants: caught 5, survived 0, invalid 0\n')


def main() -> None:
    pairs = kit_identity.forms()
    if not pairs:
        raise SystemExit('FAIL: no identity form was read')
    values = [value for value, _ in pairs]
    atomic = [v for v in values if not any(o != v and kit_identity.pattern(o).search(v) for o in values)]
    replace, want = [], []
    for value, token in pairs:
        for form in (value, value.lower(), value.upper()):
            replace.append(f'by {form}, see ({form}) and "{form}".\n')
            want.append(f'by {token}, see ({token}) and "{token}".\n')
    keep = ''.join(f'x{value} {value}9\n' for value in atomic)
    got = kit_identity.scrub(''.join(replace), pairs)
    left = sum(1 for value in values if kit_identity.pattern(value).search(got))
    checks = {
        'every form replaced by its token, the rest unchanged': got == ''.join(want),
        'no form left': left == 0,
        'a form inside a longer word kept': kit_identity.scrub(keep, pairs) == keep,
        'ordinary text unchanged': kit_identity.scrub(ORDINARY, pairs) == ORDINARY,
    }
    run = '/private/tmp/review120-rep-AbC123'
    raw = json.dumps({'type': 'result', 'session_id': 's', 'uuid': 'u', 'credential_expires_at': 'x',
                      'origin': {'kind': 'peer'}, 'result_index': 2, 'num_turns': 1,
                      'result': f'cwd {run}/work and /tmp/review120-rep-AbC123/home/tmp',
                      'nested': [{'uuid': 'u2', 'session_id': 's2', 'origin': None, 'keep': 1}]})
    kept = scrub_rep.scrub(raw, run, pairs)
    data = json.loads(kept)
    checks['no dropped key at any depth'] = not any(f'"{k}"' in kept for k in scrub_rep.DROP_KEYS)
    checks['VOID flags read before the drop'] = (data['kit_flags']['result_index'] == 2
                                                 and data['kit_flags']['origin_nonnull'] is True)
    checks['other keys kept'] = data['nested'] == [{'keep': 1}] and data['num_turns'] == 1
    checks['no run path left'] = 'review120-rep-AbC123' not in kept and data['result'].count('$REPRUN') == 2
    clean = json.loads(scrub_rep.scrub(json.dumps({'result': 'ok', 'origin': None}), run, pairs))
    checks['null origin and absent result_index read as not VOID'] = (
        clean['kit_flags']['origin_nonnull'] is False and clean['kit_flags']['result_index'] == 0)
    kinds = ', '.join(sorted({token for _, token in pairs}))
    print(f'forms: {len(pairs)} ({kinds}); replace lines: {len(replace)}; keep lines: {len(atomic)}')
    for name, ok in checks.items():
        print(f'{name}: {ok}')
    print('PASS' if all(checks.values()) else 'FAIL')
    sys.exit(0 if all(checks.values()) else 1)


if __name__ == '__main__':
    main()
