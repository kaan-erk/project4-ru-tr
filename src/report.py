"""Render actual automatic scores without claiming missing human/judge results."""
import argparse
import json
from pathlib import Path

from common import atomic_text, read_csv, validate_translation_rows
from checkpoint import input_digest, require_complete


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--translations', required=True)
    parser.add_argument('--metrics', required=True)
    parser.add_argument('--out', default='results/REPORT.md')
    parser.add_argument('--diagnostic', action='store_true')
    args = parser.parse_args()
    rows = validate_translation_rows(read_csv(args.translations))
    require_complete(args.translations, len(rows))
    scores = json.loads(Path(args.metrics).read_text(encoding='utf-8'))
    if scores['count'] != len(rows) or scores['direction'] != rows[0]['direction']:
        raise ValueError('Metrics and translations differ')
    if scores.get('translations_sha256') != input_digest(args.translations):
        raise ValueError('Metrics checksum does not match translation file')
    meta = json.loads(Path(args.translations + '.run.json').read_text(encoding='utf-8'))
    title = 'Diagnostic run — provisional seed pairs' if args.diagnostic else 'Russian → Turkish translation experiment'
    lines = [f'# {title}', '',
             '**Diagnostic only: these provisional reference pairs have not been independently verified. '
             'These scores are not FLORES+ benchmark results.**' if args.diagnostic else
             'Automatic evaluation is complete for the rows below. Independent judgments are reported separately.',
             '', f"- Direction: `{scores['direction']}`",
             f"- Evaluated rows: {len(rows)}", f"- Model: `{meta['checkpoint']}`",
             f"- Revision: `{meta['revision']}`", f"- Input SHA256: `{meta['input_sha256']}`",
             f"- Recorded run start (UTC): {meta['date_utc']}",
             f"- Device: {meta['device']}; beams: {meta['num_beams']}", '',
             f"- Generation cap: {meta['max_new_tokens']} new tokens per call; "
             f"flagged cap hits: {len(meta.get('generation_limit_hits', []))}. "
             'Capped outputs remain in corpus scores; no affected rows are removed.', '',
             f"- Final execution batch size: {meta.get('batch_size', 1)}; "
             f"recorded execution batch changes: {meta.get('execution_batch_changes', [])}", '',
             f"- Empty prediction counts (included in scores): {scores.get('empty_prediction_counts', {})}", '',
             '| Route | Corpus BLEU | chrF++ |', '| --- | ---: | ---: |']
    for route in ('direct', 'pivot'):
        score = scores[route]
        lines.append(f"| {route} | {score['corpus_bleu']:.4f} | {score['corpus_chrf2_plus_plus']:.4f} |")
    lines.extend(['', f"BLEU signature: `{scores['bleu_signature']}`", '',
                  f"chrF++ signature: `{scores['chrf_signature']}`", '',
                  '## Interpretation limits', '',
                  'These descriptive automatic scores do not establish statistical significance. '
                  'Pivot uses two model calls while direct uses one. '
                  'Independent LLM rounds, bilingual human judgments, and Cohen kappa are not reported '
                  'here because this command does not collect or verify them.', '',
                  '## Examples (first three input IDs; no score-based selection)', ''])
    for row in rows[:3]:
        lines.extend([f"### {row['id']}", '', f"Source: {row['source']}", '',
                      f"Reference: {row['reference']}", '', f"Direct: {row['direct']}", '',
                      f"English intermediate: {row['english_pivot']}", '', f"Pivot: {row['pivot']}", ''])
    atomic_text(args.out, '\n'.join(lines))
    print(f'Saved report to {args.out}')


if __name__ == '__main__':
    main()
