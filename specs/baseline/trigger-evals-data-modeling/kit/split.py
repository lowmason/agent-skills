'''The train / validation split of plan 118's trigger-eval suite (Task 11), fixed by a committed seed.

Each skill's 12 loads go 8 to train and 4 to validation, and its 8 near misses 6 to train and 2 to validation
(14 train and 6 validation per skill). Within each group, the queries are sorted by the sha256 of
'<SEED>:<text>', and the first ones go to train. The order needs no shuffle, so it is the same on
every Python version. The split is keyed by query text, and each text appears once in the suite.
'''
import hashlib

import queries

SEED = 118
TRAIN = {queries.LOAD: 8, queries.NEAR_MISS: 6}


def order_key(text: str) -> str:
    return hashlib.sha256(f'{SEED}:{text}'.encode()).hexdigest()


def assign() -> dict[str, str]:
    '''Each query text, mapped to `train` or `validation`.'''
    found = {}
    for by_id in queries.QUERIES.values():
        for label, train in TRAIN.items():
            texts = sorted((query.text for query in by_id.values() if query.label == label), key=order_key)
            for n, text in enumerate(texts):
                found[text] = 'train' if n < train else 'validation'
    return found
