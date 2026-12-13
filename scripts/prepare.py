"""Build the evaluation set from the public MT-Bench human judgments (LMSYS, CC-BY-4.0).

Turn-1 pairs only. Truth = the majority vote of the human experts who judged that pair (ties allowed).
Sample 64 pairs, 8 per MT-Bench category, seed 13. Writes data/pairs.jsonl and two prompt folders,
one with the answers in the original order and one swapped, so position bias can be measured.
"""
import collections, json, pathlib, random
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CATS = ["writing", "roleplay", "reasoning", "math", "coding", "extraction", "stem", "humanities"]  # q 81-160, 10 each

h = pd.read_parquet(ROOT / "data/raw/human.parquet")
g = pd.read_parquet(ROOT / "data/raw/gpt4_pair.parquet")
h = h[h.turn == 1]
groups = collections.defaultdict(list)
convs = {}
for r in h.itertuples():
    a, b, w = r.model_a, r.model_b, r.winner
    if a > b:  # canonical order
        a, b = b, a
        w = {"model_a": "model_b", "model_b": "model_a"}.get(w, w)
        ca, cb = r.conversation_b, r.conversation_a
    else:
        ca, cb = r.conversation_a, r.conversation_b
    k = (int(r.question_id), a, b)
    groups[k].append(w)
    convs[k] = (ca, cb)

gpt4 = {}
for r in g[g.turn == 1].itertuples():
    a, b, w = r.model_a, r.model_b, r.winner
    if a > b:
        a, b = b, a
        w = {"model_a": "model_b", "model_b": "model_a"}.get(w, w)
    gpt4[(int(r.question_id), a, b)] = "tie" if "tie" in w else w

rows = []
for k, votes in groups.items():
    c = collections.Counter(votes).most_common()
    if len(c) > 1 and c[0][1] == c[1][1]:
        continue  # humans split evenly: no truth
    ca, cb = convs[k]
    rows.append(dict(id=f"{k[0]}_{k[1]}_{k[2]}", question_id=k[0], category=CATS[(k[0] - 81) // 10], model_a=k[1], model_b=k[2],
                     question=ca[0]["content"], answer_a=ca[1]["content"], answer_b=cb[1]["content"],
                     human=c[0][0], n_humans=len(votes), human_votes=dict(collections.Counter(votes)), gpt4=gpt4.get(k)))
R = random.Random(13)
by = collections.defaultdict(list)
for r in rows:
    by[r["category"]].append(r)
sample = []
for cat in CATS:
    pool = sorted(by[cat], key=lambda r: r["id"])
    sample += R.sample(pool, 8)
for i, r in enumerate(sample):
    r["pair"] = f"P{i:02d}"
(ROOT / "data/pairs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in sample))
for folder, swap in (("evals/prompts_ab", False), ("evals/prompts_ba", True)):
    d = ROOT / folder; d.mkdir(parents=True, exist_ok=True)
    for r in sample:
        x, y = (r["answer_b"], r["answer_a"]) if swap else (r["answer_a"], r["answer_b"])
        (d / f"{r['pair']}.md").write_text(f"# Question\n\n{r['question']}\n\n# Answer 1\n\n{x}\n\n# Answer 2\n\n{y}\n")
print(len(rows), "eligible pairs;", len(sample), "sampled;", collections.Counter(r["human"] for r in sample),
      "multi-judge pairs:", sum(r["n_humans"] > 1 for r in sample), "with gpt4:", sum(r["gpt4"] is not None for r in sample))
