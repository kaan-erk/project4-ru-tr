"""Select review IDs from source data only, before inspecting system outputs."""
import argparse
import json
import random
from pathlib import Path

from common import read_csv, validate_rows, write_json
from checkpoint import input_digest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='data/flores/devtest.csv')
    parser.add_argument('--out', default='data/evaluation_sample_ids.json')
    parser.add_argument('--size', type=int, default=100)
    parser.add_argument('--seed', type=int, default=8317)
    args = parser.parse_args()
    rows = validate_rows(read_csv(args.input), ('source_ru', 'reference_tr'))
    if not 1 <= args.size <= len(rows):
        parser.error('Sample size must be between 1 and input count')
    selected = set(random.Random(args.seed).sample([row['id'] for row in rows], args.size))
    result = dict(input_sha256=input_digest(args.input), population=len(rows),
                  sample_size=args.size, seed=args.seed,
                  ids=[row['id'] for row in rows if row['id'] in selected],
                  method='Uniform ID sample without replacement; no system outputs inspected for selection')
    path = Path(args.out)
    if path.exists():
        if json.loads(path.read_text(encoding='utf-8')) != result:
            raise ValueError('Frozen review sample differs; refusing overwrite')
        print(f'Reused frozen {args.size}-ID review sample')
        return
    write_json(path, result)
    print(f'Froze {args.size} review IDs out of {len(rows)}')


if __name__ == '__main__':
    main()
