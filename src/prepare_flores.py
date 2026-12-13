"""Fetch FLORES+ Russian/Turkish, join by split and ID, freeze CSVs.

FLORES+ requires Hugging Face sign-in and acceptance of its dataset terms.
Do not use devtest to tune prompts or choose examples after model outputs.
"""
import argparse
import hashlib
import json
from pathlib import Path

from common import read_csv, validate_rows, write_csv, write_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data/flores")
    parser.add_argument("--revision", default=None, help="Pin Hub commit for reproducibility")
    args = parser.parse_args()

    out = Path(args.out)
    targets = [out / name for name in ('dev.csv', 'devtest.csv', 'manifest.json')]
    if any(path.exists() for path in targets):
        if not all(path.exists() for path in targets):
            raise ValueError('Partial frozen dataset exists; inspect it or choose a new --out')
        manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
        if manifest.get('repository') != 'openlanguagedata/flores_plus':
            raise ValueError('Unexpected frozen dataset repository')
        if args.revision and args.revision != manifest.get('revision'):
            raise ValueError('Frozen dataset revision differs; use a new --out')
        for split, expected in (('dev', 997), ('devtest', 1012)):
            path = out / f'{split}.csv'
            rows = validate_rows(read_csv(path), ('source_ru', 'reference_tr', 'split'))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if (len(rows) != expected or any(row['split'] != split for row in rows) or
                    manifest.get(f'sha256_{split}_csv') != digest):
                raise ValueError(f'Frozen {split} data/count/checksum differs; refusing overwrite')
        print(f'Reused verified frozen dataset: {out}')
        return

    from datasets import load_dataset
    from huggingface_hub import HfApi

    repo = "openlanguagedata/flores_plus"
    revision = args.revision or HfApi().dataset_info(repo).sha
    counts = {}
    for split, expected in (("dev", 997), ("devtest", 1012)):
        ru = load_dataset(repo, "rus_Cyrl", split=split, revision=revision)
        tr = load_dataset(repo, "tur_Latn", split=split, revision=revision)
        def index(dataset):
            result = {}
            for row in dataset:
                key = str(row["id"])
                if key in result:
                    raise ValueError(f"Duplicate ID: {split}/{key}")
                result[key] = row
            return result
        rus, tur = index(ru), index(tr)
        if rus.keys() != tur.keys() or len(rus) != expected:
            raise ValueError(f"Unmatched {split}: ru={len(rus)}, tr={len(tur)}")
        rows = []
        for key in sorted(rus, key=lambda x: int(x)):
            a, b = rus[key], tur[key]
            if a.get("url") != b.get("url"):
                raise ValueError(f"Article URL mismatch: {split}/{key}")
            rows.append({"id": f"{split}-{key}", "split": split,
                         "source_ru": a["text"], "reference_tr": b["text"],
                         "article_url": a.get("url", ""), "domain": a.get("domain", "")})
        validate_rows(rows, ('source_ru', 'reference_tr'))
        write_csv(out / f"{split}.csv", rows,
                  ["id", "split", "source_ru", "reference_tr", "article_url", "domain"])
        counts[split] = len(rows)
    write_json(out / "manifest.json", {"repository": repo, "revision": revision,
               "splits": counts, "license": "CC BY-SA 4.0",
               "sha256_dev_csv": hashlib.sha256((out / "dev.csv").read_bytes()).hexdigest(),
               "sha256_devtest_csv": hashlib.sha256((out / "devtest.csv").read_bytes()).hexdigest()})
    print(f"Saved {counts}; revision {revision}")


if __name__ == "__main__":
    main()
