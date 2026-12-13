import csv
import json
import os
import tempfile
from pathlib import Path


def atomic_text(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def validate_rows(rows, required=(), single_direction=False):
    if not rows:
        raise ValueError('Input contains no rows')
    seen = set()
    for row in rows:
        key = row.get('id')
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError(f'Empty or duplicate ID: {key!r}')
        seen.add(key)
        for field in required:
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f'Missing {field}: {key}')
    if single_direction:
        directions = {row.get('direction') for row in rows}
        allowed = {'rus_Cyrl->tur_Latn', 'tur_Latn->rus_Cyrl'}
        if len(directions) != 1 or not directions <= allowed:
            raise ValueError('Expected one supported language direction per file')
    return rows


def validate_translation_rows(rows):
    validate_rows(rows, ('source', 'reference'), single_direction=True)
    for row in rows:
        for field in ('direct', 'pivot'):
            if not isinstance(row.get(field), str):
                raise ValueError(f'Missing prediction column {field}: {row["id"]}')
    return rows


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, fields):
    import io
    handle = io.StringIO(newline='')
    writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    atomic_text(path, handle.getvalue())


def write_json(path, value):
    atomic_text(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))
