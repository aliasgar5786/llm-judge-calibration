"""Calibrate judges against human experts on MT-Bench turn-1 pairs. python evals/run_eval.py -> evals/RESULTS.md"""
import collections, json, pathlib, random, sys
import pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from judgecal.metrics import agreement, cohen_kappa, debias, decisive, flipped, from_order, position_consistency, wilson

pairs = [json.loads(l) for l in (ROOT / "data/pairs.jsonl").read_text().splitlines()]
truth = {p["pair"]: p["human"] for p in pairs}
cat = {p["pair"]: p["category"] for p in pairs}

# baselines
R = random.Random(0)
judges = {"Always tie (majority-class floor)": {k: "tie" for k in truth},
          "Random": {k: R.choice(["model_a", "model_b", "tie"]) for k in truth}}
def longer(p, margin=0.10):
    la, lb = len(p["answer_a"]), len(p["answer_b"])
    if abs(la - lb) <= margin * max(la, lb): return "tie"
    return "model_a" if la > lb else "model_b"
judges["Longer answer wins"] = {p["pair"]: longer(p) for p in pairs}
judges["GPT-4 judge (published MT-Bench judgments)"] = {p["pair"]: p["gpt4"] for p in pairs}
ab = from_order(json.loads((ROOT / "evals/preds/claude_ab.json").read_text()), swapped=False)
ba = from_order(json.loads((ROOT / "evals/preds/claude_ba.json").read_text()), swapped=True)
judges["Claude judge, original order (preview)"] = ab
judges["Claude judge, swapped order (preview)"] = ba
judges["Claude judge, both orders must agree (preview)"] = debias(ab, ba)

# human ceiling: leave-one-out over every turn-1 pair in the full dataset with 3+ human votes
h = pd.read_parquet(ROOT / "data/raw/human.parquet"); h = h[h.turn == 1]
votes = collections.defaultdict(list)
for r in h.itertuples():
    a, b, w = r.model_a, r.model_b, r.winner
    if a > b: a, b, w = b, a, {"model_a": "model_b", "model_b": "model_a"}.get(w, w)
    votes[(r.question_id, a, b)].append(w)
hk = hn = 0
for v in votes.values():
    if len(v) < 3: continue
    for i, x in enumerate(v):
        rest = collections.Counter(v[:i] + v[i + 1:]).most_common()
        if len(rest) > 1 and rest[0][1] == rest[1][1]: continue
        hk += x == rest[0][0]; hn += 1

L = ["# Judge calibration results", "",
     f"64 turn-1 pairs from the public MT-Bench human judgments (8 per category), truth = majority of human expert votes "
     f"({collections.Counter(truth.values())['tie']} ties). Human ceiling: a single expert agrees with the other experts' majority "
     f"{hk}/{hn} = {hk/hn:.0%} of the time (leave-one-out, all turn-1 pairs with 3+ votes).", "",
     "| Judge | Agrees with humans (3-way) | Cohen's kappa | Picks the human winner (decisive pairs) | Opposite winner | ", "|---|---|---|---|---|"]
for name, p in judges.items():
    k, n = agreement(p, truth); lo, hi = wilson(k, n); dk, dn = decisive(p, truth)
    L.append(f"| {name} | {k}/{n} ({k/n:.0%}, CI {lo:.0%} to {hi:.0%}) | {cohen_kappa(p, truth):.2f} | {dk}/{dn} ({dk/dn:.0%}) | {flipped(p, truth)} |")
pc, pn = position_consistency(ab, ba)
L += ["", f"**Position consistency:** the Claude judge gave the same verdict in both orders on {pc}/{pn} pairs ({pc/pn:.0%})."]
# length bias: decisive pairs where humans preferred the shorter answer
short = [p["pair"] for p in pairs if p["human"] != "tie" and len(p["answer_" + p["human"][-1]]) < len(p["answer_" + ("b" if p["human"] == "model_a" else "a")])]
L += ["", f"**Length bias check:** on the {len(short)} pairs where humans preferred the SHORTER answer:", "",
      "| Judge | Picked the human winner | Picked the longer answer |", "|---|---|---|"]
for name in ["Longer answer wins", "GPT-4 judge (published MT-Bench judgments)", "Claude judge, both orders must agree (preview)"]:
    p = judges[name]
    L.append(f"| {name} | {sum(p[k] == truth[k] for k in short)}/{len(short)} | {sum(p[k] not in ('tie', truth[k]) for k in short)}/{len(short)} |")
best = judges["Claude judge, both orders must agree (preview)"]
L += ["", "**By category (Claude, both orders must agree; n = 8 each, too small to decide alone):**", "",
      "| Category | Agrees with humans | Opposite winner |", "|---|---|---|"]
for c in ["writing", "roleplay", "reasoning", "math", "coding", "extraction", "stem", "humanities"]:
    ks = [k for k in truth if cat[k] == c]
    L.append(f"| {c} | {sum(best[k] == truth[k] for k in ks)}/8 | {sum({best[k], truth[k]} == {'model_a', 'model_b'} for k in ks)} |")
(ROOT / "evals/RESULTS.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
