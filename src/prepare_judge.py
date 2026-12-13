"""Blind labels, predeclare mapping, and create separate round 1/2/3 inputs."""
import argparse
import random
import json
from pathlib import Path

from common import read_csv, validate_translation_rows, write_csv, write_json
from checkpoint import input_digest, require_complete


INSTRUCTION = (
    "Compare two translations against the ORIGINAL source. Identify source spans "
    "that support names, roles, numbers, negation, dates and commitments. "
    "Return exactly one choice: A, B, tie, or review. Use review when source "
    "or context is insufficient. Explain briefly with cited source spans. "
    "Do not assume the provided reference is always correct."
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out-prefix", default="results/judge")
    p.add_argument("--seed", type=int, default=8317)
    p.add_argument('--ids-file', help='Frozen review sample selected from source IDs')
    args = p.parse_args()
    targets = [f'{args.out_prefix}_round{i}.csv' for i in (1, 2, 3)] + [
        args.out_prefix + suffix for suffix in ('_secret_mapping.csv', '_human_blind.csv', '_protocol.json',
                                                '_sample_translations.csv')]
    if any(Path(path).exists() for path in targets):
        raise ValueError('Judge files already exist; choose a new prefix to preserve recorded votes')
    rows = validate_translation_rows(read_csv(args.input))
    require_complete(args.input, len(rows))
    population = len(rows)
    selection = None
    if args.ids_file:
        selection = json.loads(Path(args.ids_file).read_text(encoding='utf-8'))
        ids = selection['ids']
        if (not ids or len(ids) != len(set(ids)) or not set(ids) <= {r['id'] for r in rows}
                or selection.get('population') != population or selection.get('sample_size') != len(ids)):
            raise ValueError('Review selection does not match translation population')
        metadata = json.loads(Path(args.input + '.run.json').read_text(encoding='utf-8'))
        if selection['input_sha256'] != metadata['input_sha256']:
            raise ValueError('Review IDs were frozen for a different source file')
        rows = [row for row in rows if row['id'] in set(ids)]
    rng = random.Random(args.seed)
    mapping, rounds = [], {1: [], 2: [], 3: []}
    for row in rows:
        first = rng.choice(("direct", "pivot"))
        second = "pivot" if first == "direct" else "direct"
        mapping.append({"id": row["id"], "round1_A": first, "round1_B": second,
                        "round2_A": second, "round2_B": first,
                        "round3_A": first, "round3_B": second})
        for round_no in (1, 2, 3):
            a, b = ((first, second) if round_no != 2 else (second, first))
            prompt = (INSTRUCTION + "\nSource language direction: " + row["direction"] +
                      "\nSource: " + row["source"] + "\nA: " + row[a] +
                      "\nB: " + row[b])
            if round_no == 3:
                prompt += "\nReference (may contain errors): " + row["reference"]
            rounds[round_no].append({"id": row["id"], "prompt": prompt,
                                     "choice": "", "evidence": "", "confidence": ""})
    write_csv(args.out_prefix + "_secret_mapping.csv", mapping,
              ["id", "round1_A", "round1_B", "round2_A", "round2_B", "round3_A", "round3_B"])
    for round_no, values in rounds.items():
        write_csv(f"{args.out_prefix}_round{round_no}.csv", values,
                  ["id", "prompt", "choice", "evidence", "confidence"])
    write_csv(args.out_prefix + "_human_blind.csv",
              [{"id": r["id"], "source": r["source"], "candidate_A": r[m["round1_A"]],
                "candidate_B": r[m["round1_B"]], "human_choice": "", "notes": ""}
               for r, m in zip(rows, mapping)],
              ["id", "source", "candidate_A", "candidate_B", "human_choice", "notes"])
    write_json(args.out_prefix + "_protocol.json", {"seed": args.seed,
        'translation_file_sha256': input_digest(args.input), 'population': population,
        'reviewed_items': len(rows), 'selection': selection,
        "instructions": "Run each round in a new session. Round 2 swaps A/B. Keep mapping and human decisions hidden. Round 3 reveals reference. Record judge model/version/date/prompts."})
    write_csv(args.out_prefix + '_sample_translations.csv', rows, rows[0].keys())
    print(f"Created three rounds and blind review template for {len(rows)} IDs")


if __name__ == "__main__":
    main()
