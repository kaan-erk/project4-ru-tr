"""Compute corpus BLEU and chrF on exactly the paired translation rows."""
import argparse
import re

from common import read_csv, validate_translation_rows, write_json
from checkpoint import input_digest, require_complete

CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", default="results/metrics.json")
    args = p.parse_args()
    from sacrebleu.metrics import BLEU, CHRF

    rows = validate_translation_rows(read_csv(args.input))
    require_complete(args.input, len(rows))
    refs = [r["reference"] for r in rows]
    direction = rows[0]["direction"]
    target_lang = direction.split("->", 1)[-1]
    metric_bleu, metric_chrf = BLEU(), CHRF(word_order=2)
    result = {"direction": direction, "count": len(rows),
              "translations_sha256": input_digest(args.input)}
    result["empty_prediction_counts"] = {route: sum(not r[route].strip() for r in rows)
                                         for route in ("direct", "pivot")}
    result["cyrillic_leakage_counts"] = {
        route: (sum(bool(CYRILLIC_RE.search(r[route])) for r in rows)
                if "Cyrl" not in target_lang else 0)
        for route in ("direct", "pivot")
    }
    for route in ("direct", "pivot"):
        hypotheses = [r[route] for r in rows]
        result[route] = {"corpus_bleu": metric_bleu.corpus_score(hypotheses, [refs]).score,
                         "corpus_chrf2_plus_plus": metric_chrf.corpus_score(hypotheses, [refs]).score}
    result["bleu_signature"] = str(metric_bleu.get_signature())
    result["chrf_signature"] = str(metric_chrf.get_signature())
    write_json(args.out, result)
    print(result)


if __name__ == "__main__":
    main()
