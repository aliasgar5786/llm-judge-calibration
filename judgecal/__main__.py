"""Calibrate your own judge: python -m judgecal --truth labels.jsonl --ab judge_ab.json [--ba judge_ba.json] [--min-agree 0.75]

labels.jsonl: one {"pair": id, "human": "model_a"|"model_b"|"tie", "category": ...} per line (your hand labels).
judge_ab.json / judge_ba.json: {"id": "1"|"2"|"tie"} from your judge, original and swapped order.
Prints agreement, kappa, position consistency and, per category, whether the judge is trusted to grade alone.
"""
import argparse, collections, json, pathlib, sys
from .metrics import agreement, cohen_kappa, debias, flipped, from_order, position_consistency, wilson


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--truth", required=True); ap.add_argument("--ab", required=True); ap.add_argument("--ba")
    ap.add_argument("--min-agree", type=float, default=0.75, help="trust a category when the CI lower bound clears this")
    a = ap.parse_args(argv)
    rows = [json.loads(l) for l in pathlib.Path(a.truth).read_text().splitlines() if l.strip()]
    truth = {r["pair"]: r["human"] for r in rows}; cat = {r["pair"]: r.get("category", "all") for r in rows}
    ab = from_order(json.loads(pathlib.Path(a.ab).read_text()), False)
    j = ab
    if a.ba:
        ba = from_order(json.loads(pathlib.Path(a.ba).read_text()), True)
        pc, pn = position_consistency(ab, ba); j = debias(ab, ba)
        print(f"position consistency {pc}/{pn} ({pc/pn:.0%})")
    k, n = agreement(j, truth)
    print(f"agreement {k}/{n} ({k/n:.0%}), kappa {cohen_kappa(j, truth):.2f}, opposite winner {flipped(j, truth)}")
    for c in sorted(set(cat.values())):
        ks = [x for x in truth if cat[x] == c]
        kk = sum(j.get(x) == truth[x] for x in ks); lo, _ = wilson(kk, len(ks))
        verdict = "judge may grade alone" if lo >= a.min_agree else "keep a human in the loop"
        print(f"  {c:<12} {kk}/{len(ks)}  CI low {lo:.0%}  -> {verdict}")


if __name__ == "__main__":
    sys.exit(main())
