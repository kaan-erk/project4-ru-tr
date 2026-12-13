"""Summarize completed LLM rounds independently of pending human labels."""
import argparse
from collections import Counter

from common import read_csv, validate_rows, write_csv, write_json
from calibrate import VALID, canonical, indexed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--translations', default='results/judge_sample_translations.csv')
    parser.add_argument('--prefix', default='results/judge')
    parser.add_argument('--out', default='results/judge_summary.json')
    parser.add_argument('--human-status', choices=('not_collected', 'not_performed'), default='not_collected',
                        help='Disclosure only; human labels are never inferred from LLM votes')
    args = parser.parse_args()
    translations = indexed(args.translations)
    validate_rows(list(translations.values()), single_direction=True)
    mapping = indexed(args.prefix + '_secret_mapping.csv')
    rounds = [indexed(f'{args.prefix}_round{i}.csv') for i in (1, 2, 3)]
    ids = set(translations)
    if any(set(group) != ids for group in (mapping, *rounds)):
        raise ValueError('Judge and translation ID sets differ')
    items = []
    for key in translations:
        m = mapping[key]
        if (m.get('round2_A') != m.get('round1_B') or
                m.get('round2_B') != m.get('round1_A') or
                m.get('round3_A') != m.get('round1_A') or
                m.get('round3_B') != m.get('round1_B')):
            raise ValueError(f'Invalid swap/reference mapping: {key}')
        item = dict(id=key)
        for number, group in enumerate(rounds, 1):
            row = group[key]
            choice = row.get('choice', '').strip()
            if choice not in VALID or not row.get('evidence', '').strip():
                raise ValueError(f'Missing decision/source evidence: round {number}/{key}')
            if {m.get(f'round{number}_A'), m.get(f'round{number}_B')} != {'direct', 'pivot'}:
                raise ValueError(f'Invalid mapping: {key}')
            item[f'round{number}'] = canonical(choice, m, f'round{number}')
        item['swap_conflict'] = 'review' not in (item['round1'], item['round2']) and item['round1'] != item['round2']
        item['reference_conflict'] = 'review' not in (item['round1'], item['round3']) and item['round1'] != item['round3']
        items.append(item)
    result = dict(direction=next(iter(translations.values()))['direction'], items=len(items),
                  human_evaluation_status=args.human_status,
                  cohen_kappa=None,
                  swap_conflicts=sum(r['swap_conflict'] for r in items),
                  reference_round_conflicts=sum(r['reference_conflict'] for r in items),
                  overlapping_conflicts=sum(r['swap_conflict'] and r['reference_conflict'] for r in items),
                  unique_conflict_items=sum(r['swap_conflict'] or r['reference_conflict'] for r in items))
    for number in (1, 2, 3):
        counts = Counter(row[f'round{number}'] for row in items)
        result[f'round{number}'] = {label: counts[label] for label in ('direct', 'pivot', 'tie', 'review')}
        result[f'round{number}']['coverage'] = (len(items) - counts['review']) / len(items)
    write_json(args.out, result)
    write_csv(args.out + '.items.csv', items,
              ['id', 'round1', 'round2', 'round3', 'swap_conflict', 'reference_conflict'])
    print(result)


if __name__ == '__main__':
    main()
