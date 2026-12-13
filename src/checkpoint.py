"""Validate resumable experiment files before loading a costly model."""
import hashlib
import json
from pathlib import Path

from common import read_csv, validate_translation_rows, write_csv, write_json

FIELDS = ['id', 'direction', 'source', 'reference', 'direct', 'english_pivot', 'pivot']


def input_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require_complete(path, count):
    meta = Path(str(path) + '.run.json')
    if meta.exists():
        run = json.loads(meta.read_text(encoding='utf-8'))
        if run.get('status') != 'complete' or run.get('input_count') != count:
            raise ValueError('Translation run is incomplete; resume it before evaluation')


def restore(output, expected, rows, src_field, ref_field):
    meta = Path(str(output) + '.run.json')
    if not meta.exists():
        raise ValueError('Resume requires the original .run.json metadata')
    recorded = json.loads(meta.read_text(encoding='utf-8'))
    for key, value in expected.items():
        if recorded.get(key) != value:
            raise ValueError(f'Resume configuration mismatch: {key}')
    if not Path(output).exists():
        return [], recorded
    completed = validate_translation_rows(read_csv(output))
    recorded_empty = {(hit['id'], hit['stage']) for hit in recorded.get('empty_output_hits', [])}
    for row in completed:
        for field in ('direct', 'english_pivot', 'pivot'):
            if not isinstance(row.get(field), str):
                raise ValueError(f'Missing prediction column: {field}')
            if not row[field].strip() and (row['id'], field) not in recorded_empty:
                raise ValueError('Empty checkpoint prediction without recorded model-failure flag')
    if len(completed) > len(rows):
        raise ValueError('Checkpoint is longer than input')
    for saved, source in zip(completed, rows):
        if (saved['id'], saved['source'], saved['reference'], saved['direction']) != (
            source['id'], source[src_field], source[ref_field], expected['direction']
        ):
            raise ValueError('Checkpoint is not an unchanged prefix of input')
    return completed, recorded


def save(output, outputs, metadata):
    # CSV first: a crash between files is safe because restore checks every row.
    if outputs:
        write_csv(output, outputs, FIELDS)
    metadata['completed_count'] = len(outputs)
    metadata['status'] = 'complete' if len(outputs) == metadata['input_count'] else 'running'
    write_json(str(output) + '.run.json', metadata)
