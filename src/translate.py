import argparse
import datetime
import importlib.metadata
import json
import random
from pathlib import Path

from common import read_csv, validate_rows
from checkpoint import input_digest, restore, save

CHECKPOINT = 'facebook/nllb-200-distilled-600M'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--out', default='results/translations.csv')
    p.add_argument('--reverse', action='store_true')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--revision', default=None, help='Pinned checkpoint commit')
    p.add_argument('--resume', action='store_true', help='Resume unchanged input and settings')
    p.add_argument('--limit', type=int, help='First N rows for a separately named diagnostic run')
    p.add_argument('--threads', type=int, default=4, help='Torch CPU threads')
    p.add_argument('--batch-size', type=int, default=2, help='Sentences per inference batch')
    p.add_argument('--max-new-tokens', type=int, default=512, help='Fixed generation cap for every route')
    p.add_argument('--allow-batch-change', action='store_true',
                   help='Explicitly record an execution-only batch change while resuming')
    args = p.parse_args()
    if args.allow_batch_change and not args.resume:
        p.error('--allow-batch-change requires --resume')
    if (args.threads < 1 or args.batch_size < 1 or args.max_new_tokens < 2 or
            (args.limit is not None and args.limit < 1)):
        p.error('Threads/batch/limit must be positive; --max-new-tokens must be >= 2')
    src_field, ref_field = (('reference_tr', 'source_ru') if args.reverse
                            else ('source_ru', 'reference_tr'))
    source_lang, target_lang = (('tur_Latn', 'rus_Cyrl') if args.reverse
                                else ('rus_Cyrl', 'tur_Latn'))
    rows = validate_rows(read_csv(args.input), (src_field, ref_field))
    if args.limit is not None:
        rows = rows[:args.limit]
    output = Path(args.out)
    meta = Path(args.out + '.run.json')
    if not args.resume and (output.exists() or meta.exists()):
        p.error('Output exists: use --resume or a different --out; results are never overwritten')
    expected = dict(checkpoint=CHECKPOINT, input_sha256=input_digest(args.input),
                    input_count=len(rows), limit=args.limit, seed=args.seed,
                    direction=f'{source_lang}->{target_lang}', num_beams=4,
                    do_sample=False, max_new_tokens=args.max_new_tokens, max_source_tokens=512,
                    threads=args.threads, batch_size=args.batch_size,
                    generation_limit_policy='retain and explicitly report cap hits')
    outputs = []
    metadata = None
    if args.resume:
        if args.allow_batch_change:
            expected.pop('batch_size')
        if args.revision is not None:
            expected['revision'] = args.revision
        outputs, metadata = restore(output, expected, rows, src_field, ref_field)
        if len(outputs) == len(rows):
            save(output, outputs, metadata)
            print(f'Already complete: {len(outputs)} rows')
            return

    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    from huggingface_hub import HfApi

    torch.set_num_threads(args.threads)
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    versions = {name: importlib.metadata.version(name)
                for name in ('torch', 'transformers', 'sentencepiece', 'huggingface_hub')}
    if metadata is None:
        revision = HfApi().model_info(CHECKPOINT, revision=args.revision).sha
        metadata = dict(expected, revision=revision, device=device, versions=versions,
                        input=str(Path(args.input).resolve()),
                        date_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
        save(output, outputs, metadata)
    elif metadata.get('device') != device or metadata.get('versions') != versions:
        raise ValueError('Device/package versions changed; use the original environment to resume')
    if args.allow_batch_change and metadata.get('batch_size') != args.batch_size:
        metadata.setdefault('execution_batch_changes', []).append(dict(
            after_completed_rows=len(outputs), previous=metadata.get('batch_size'),
            new=args.batch_size, reason='Explicit execution-memory adjustment; decoding unchanged'))
        metadata['batch_size'] = args.batch_size
        save(output, outputs, metadata)

    print(f'Loading {CHECKPOINT}@{metadata["revision"]} on {device}', flush=True)
    tok = AutoTokenizer.from_pretrained(CHECKPOINT, revision=metadata['revision'])
    model = AutoModelForSeq2SeqLM.from_pretrained(CHECKPOINT, revision=metadata['revision']).to(device).eval()

    @torch.inference_mode()
    def translate(texts, src, target):
        tok.src_lang = src
        batch = tok(texts, return_tensors='pt', padding=True, truncation=False)
        if any(length > 512 for length in batch.attention_mask.sum(dim=1).tolist()):
            raise ValueError('Source exceeds 512 tokens; resolve before evaluation')
        target_id = tok.convert_tokens_to_ids(target)
        if target_id is None or target_id == tok.unk_token_id:
            raise ValueError(f'Unsupported target language: {target}')
        ids = model.generate(**batch.to(device), forced_bos_token_id=target_id,
                             num_beams=4, do_sample=False, max_new_tokens=args.max_new_tokens)
        eos = model.generation_config.eos_token_id
        eos_ids = eos if isinstance(eos, list) else [eos]
        capped = [not any(token in eos_ids for token in sequence[2:].tolist()) for sequence in ids]
        result = tok.batch_decode(ids, skip_special_tokens=True)
        return result, capped, [not text.strip() for text in result]

    try:
        for start in range(len(outputs), len(rows), args.batch_size):
            group = rows[start:start + args.batch_size]
            sources = [row[src_field] for row in group]
            direct, direct_capped, direct_empty = translate(sources, source_lang, target_lang)
            english, english_capped, english_empty = translate(sources, source_lang, 'eng_Latn')
            pivot, pivot_capped, pivot_empty = translate(english, 'eng_Latn', target_lang)
            for row, source, d, e, p, dc, ec, pc, de, ee, pe in zip(
                    group, sources, direct, english, pivot, direct_capped, english_capped, pivot_capped,
                    direct_empty, english_empty, pivot_empty):
                hits = metadata.setdefault('generation_limit_hits', [])
                for stage, capped in (('direct', dc), ('english_pivot', ec), ('pivot', pc)):
                    if capped:
                        hits.append(dict(id=row['id'], stage=stage, limit=args.max_new_tokens))
                        print(f"Generation cap hit: {row['id']}/{stage}; retained and flagged", flush=True)
                for stage, empty in (('direct', de), ('english_pivot', ee), ('pivot', pe)):
                    if empty:
                        metadata.setdefault('empty_output_hits', []).append(dict(id=row['id'], stage=stage))
                        print(f"Empty output: {row['id']}/{stage}; retained and flagged", flush=True)
                outputs.append(dict(id=row['id'], direction=expected['direction'], source=source,
                                    reference=row[ref_field], direct=d,
                                    english_pivot=e, pivot=p))
                save(output, outputs, metadata)
            print(f'{len(outputs)}/{len(rows)} saved', flush=True)
    except (Exception, KeyboardInterrupt):
        metadata['status'] = 'interrupted'
        from common import write_json
        write_json(meta, metadata)
        raise
    print(f'Saved {len(outputs)} rows to {output}')


if __name__ == '__main__':
    main()
