'''Write the kept copy of one raw rep JSON: VOID flags first, then the scrub.

Usage (run_reps.sh calls it from the kit directory):
  uv run --no-project -q python scrub_rep.py <raw-json> <kept-json> <run-dir>
1. It reads the raw JSON and records, under `kit_flags`, what the VOID rule needs before any key
   is dropped: `result_index` (0 when absent), `origin_nonnull` (true when an `origin` key at any
   depth holds a value other than null), `num_turns`, the iteration types other than `message`,
   and the number of models in `modelUsage`.
2. It drops DROP_KEYS at any depth.
3. It writes the rep's run directory (both its /tmp and /private/tmp forms) as `$REPRUN`, the
   real home directory as `~`, and the user's identity forms as kit_identity.py's tokens.
Raw text that is not a JSON object is kept as text, with step 3 applied.
'''
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_identity  # noqa: E402

DROP_KEYS = frozenset({'origin', 'session_id', 'uuid', 'credential_expires_at'})


def drop_keys(value):
    if isinstance(value, dict):
        return {k: drop_keys(v) for k, v in value.items() if k not in DROP_KEYS}
    if isinstance(value, list):
        return [drop_keys(v) for v in value]
    return value


def origin_nonnull(value) -> bool:
    if isinstance(value, dict):
        if value.get('origin') is not None:
            return True
        return any(origin_nonnull(v) for v in value.values())
    if isinstance(value, list):
        return any(origin_nonnull(v) for v in value)
    return False


def flags(data: dict) -> dict:
    iterations = (data.get('usage') or {}).get('iterations')
    kinds = sorted({str(i.get('type')) for i in iterations if isinstance(i, dict)} - {'message'}) \
        if isinstance(iterations, list) else []
    return {
        'result_index': data.get('result_index', 0),
        'origin_nonnull': origin_nonnull(data),
        'num_turns': data.get('num_turns'),
        'extra_iteration_types': kinds,
        'models': len(data.get('modelUsage') or {}),
    }


def scrub_text(text: str, run_dir: str, pairs=None) -> str:
    run_dir = run_dir.rstrip('/')
    forms = {run_dir}
    if run_dir.startswith('/private/'):
        forms.add(run_dir[len('/private'):])
    else:
        forms.add('/private' + run_dir)
    for form in sorted(forms, key=len, reverse=True):
        text = text.replace(form, '$REPRUN')
    text = text.replace(str(Path.home()), '~')
    return kit_identity.scrub(text, pairs)


def scrub(raw_text: str, run_dir: str, pairs=None) -> str:
    try:
        data = json.loads(raw_text or '{}')
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        data = drop_keys(data)
        data['kit_flags'] = flags(json.loads(raw_text or '{}'))
        raw_text = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
    return scrub_text(raw_text, run_dir, pairs)


def main() -> None:
    raw, dest, run_dir = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    text = raw.read_text(errors='replace') if raw.exists() else ''
    tmp = dest.with_suffix('.tmp')
    tmp.write_text(scrub(text, run_dir))
    os.replace(tmp, dest)


if __name__ == '__main__':
    main()
