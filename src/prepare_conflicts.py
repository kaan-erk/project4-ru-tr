"""Export a post-calibration adjudication queue without fabricating human decisions."""
import argparse
from pathlib import Path

from common import read_csv, validate_translation_rows, write_csv, write_json
from calibrate import indexed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--translations', default='results/judge_sample_translations.csv')
    parser.add_argument('--items', default='results/judge_summary.json.items.csv')
    parser.add_argument('--out-prefix', default='results/conflict_review')
    args = parser.parse_args()
    translations = indexed(args.translations)
    validate_translation_rows(list(translations.values()))
    items = indexed(args.items)
    if set(items) != set(translations):
        raise ValueError('Translation and judgment ID sets differ')
    queue = []
    public = []
    allowed = {'direct', 'pivot', 'tie', 'review'}
    for key, item in items.items():
        a, b, c = [item.get(f'round{i}') for i in (1, 2, 3)]
        if any(choice not in allowed for choice in (a, b, c)):
            raise ValueError(f'Invalid canonical judgment: {key}')
        swap, reference = a != b, a != c
        if not (swap or reference):
            continue
        entry = dict(id=key, round1=a, round2=b, round3=c,
                     swap_conflict=swap, reference_conflict=reference,
                     human_review_status='required_not_performed')
        public.append(entry)
        row = translations[key]
        queue.append(dict(entry, source=row['source'], reference=row['reference'],
                          direct=row['direct'], english_pivot=row['english_pivot'], pivot=row['pivot'],
                          human_adjudication='', reviewer_evidence=''))
    target = Path(args.out_prefix + '.csv')
    if target.exists():
        old = read_csv(target)
        if any(row.get('human_adjudication', '').strip() or row.get('reviewer_evidence', '').strip() for row in old):
            raise ValueError('Existing human adjudication would be overwritten; choose a new prefix')
    fields = ['id', 'round1', 'round2', 'round3', 'swap_conflict', 'reference_conflict',
              'human_review_status', 'source', 'reference', 'direct', 'english_pivot', 'pivot',
              'human_adjudication', 'reviewer_evidence']
    write_csv(target, queue, fields)
    write_csv(args.out_prefix + '.index.csv', public, fields[:7])
    write_json(args.out_prefix + '.json', dict(items=len(items),
               swap_conflicts=sum(r['swap_conflict'] for r in public),
               reference_round_conflicts=sum(r['reference_conflict'] for r in public),
               overlap=sum(r['swap_conflict'] and r['reference_conflict'] for r in public),
               unique_conflict_items=len(public), independently_human_reviewed=0,
               human_review_status='required_not_performed', cohen_kappa=None,
               instruction='This queue reveals system routes and judge votes. Keep it separate from blind calibration; an independent reviewer must record blind calibration decisions first.'))
    print(f'Flagged {len(queue)} unique conflicts; 0 human adjudications generated.')


if __name__ == '__main__':
    main()
