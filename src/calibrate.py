"""Unblind recorded decisions and compute coverage and Cohen's kappa.

Kappa is reported on decisions where both judge and human chose A/B/tie;
review is an abstention and is counted separately. Never pool directions.
"""
import argparse
import math

from common import read_csv, validate_rows, write_csv, write_json


VALID = {"A", "B", "tie", "review"}


def canonical(choice, mapping, prefix):
    if choice in ("tie", "review"):
        return choice
    return mapping[prefix + "_" + choice]


def indexed(path):
    rows = validate_rows(read_csv(path))
    return {r["id"]: r for r in rows}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--translations", required=True)
    p.add_argument("--prefix", default="results/judge")
    p.add_argument("--out", default="results/calibration.json")
    args = p.parse_args()
    from sklearn.metrics import cohen_kappa_score

    translations = indexed(args.translations)
    validate_rows(list(translations.values()), single_direction=True)
    mapping = indexed(args.prefix + "_secret_mapping.csv")
    rounds = [indexed(f"{args.prefix}_round{i}.csv") for i in (1, 2, 3)]
    human = indexed(args.prefix + "_human_blind.csv")
    ids = set(translations)
    if any(set(group) != ids for group in [mapping, human, *rounds]):
        raise ValueError("ID sets differ; no partial or mismatched evaluation")
    details, y_human, y_judge = [], [], []
    for key in sorted(ids):
        m = mapping[key]
        for round_no in (1, 2, 3):
            if {m.get(f'round{round_no}_A'), m.get(f'round{round_no}_B')} != {'direct', 'pivot'}:
                raise ValueError(f'Invalid blind mapping: {key}')
        if (m['round2_A'] != m['round1_B'] or m['round2_B'] != m['round1_A'] or
                m['round3_A'] != m['round1_A'] or m['round3_B'] != m['round1_B']):
            raise ValueError(f'Invalid swap/reference mapping: {key}')
        choices = [r[key]["choice"].strip() for r in rounds]
        h = human[key]["human_choice"].strip()
        if any(c not in VALID for c in [*choices, h]):
            raise ValueError(f"Incomplete/invalid decisions for {key}")
        c1, c2, c3 = (canonical(c, m, f"round{i}") for i, c in enumerate(choices, 1))
        hc = canonical(h, m, "round1")
        conflict = ("review" not in (c1, c2) and c1 != c2) or ("review" not in (c1, c3) and c1 != c3)
        if hc != "review" and c1 != "review":
            y_human.append(hc)
            y_judge.append(c1)
        details.append({"id": key, "direction": translations[key]["direction"],
                        "judge_round1": c1, "judge_round2": c2,
                        "judge_round3": c3, "human": hc,
                        "conflict": conflict, "human_disagreement":
                            hc != c1 if hc != 'review' and c1 != 'review' else None})
    directions = {d["direction"] for d in details}
    if len(directions) != 1:
        raise ValueError("Calibrate directions separately")
    decided = len(y_human)
    result = {"direction": next(iter(directions)), "items": len(ids),
              "judge_round1_coverage": sum(d["judge_round1"] != "review" for d in details) / len(ids),
              "joint_decisions": decided, "agreement_on_joint_decisions":
                  sum(a == b for a, b in zip(y_human, y_judge)) / decided if decided else None,
              "cohen_kappa_on_joint_decisions":
                  float(cohen_kappa_score(y_human, y_judge, labels=["direct", "pivot", "tie"]))
                  if decided >= 2 else None,
              "swap_conflicts": sum("review" not in (d["judge_round1"], d["judge_round2"]) and d["judge_round1"] != d["judge_round2"] for d in details),
              "reference_round_conflicts": sum("review" not in (d["judge_round1"], d["judge_round3"]) and d["judge_round1"] != d["judge_round3"] for d in details)}
    kappa = result['cohen_kappa_on_joint_decisions']
    if kappa is not None and not math.isfinite(kappa):
        result['cohen_kappa_on_joint_decisions'] = None
        result['kappa_note'] = 'Undefined: expected agreement is one (constant identical labels).'
    write_json(args.out, result)
    write_csv(args.out + ".items.csv", details,
              ["id", "direction", "judge_round1", "judge_round2", "judge_round3",
               "human", "conflict", "human_disagreement"])
    print(result)


if __name__ == "__main__":
    main()
