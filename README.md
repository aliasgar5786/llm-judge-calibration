# Judge Calibration: can you trust an LLM to grade your agent?

## Results in plain English

- **Headline:** Claude, used as a grader, agreed with human experts **70%** of the time on 64 answer pairs. Humans agree with each other **75%** of the time.
- **What it means:** an AI grader is close to as reliable as a second human on this data, but not everywhere: it was trustworthy on reasoning questions (7 of 8) and weak on writing (4 of 8). The tool tells you, per category, where to trust it.
- **Compared with:** GPT-4 as the grader (published results) agreed **66%**; "pick the longer answer" agreed 53%.
- **Caveat:** 64 pairs from a public dataset; the Claude run is a preview.

Teams that ship agents grade them with another LLM ("LLM as judge") because people are slow. Before that judge's scores mean anything, someone has to check it against people. This repo is that check, run on public data with real human expert labels, plus a small tool to run the same check on your own labels.

**Data:** 64 pairs from the public [MT-Bench human judgments](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments) (LMSYS, CC-BY-4.0): one question, two model answers, and expert votes on which is better. Eight pairs per category (writing, roleplay, reasoning, math, coding, extraction, STEM, humanities), turn 1 only, seed 13. Truth is the majority of the human votes; pairs where humans split evenly are left out.

## Results

| Judge | Agrees with humans (3-way) | Cohen's kappa | Picks the human winner | Opposite winner |
|---|---|---|---|---|
| Always "tie" (floor) | 19/64 (30%) | 0.00 | 0/45 | 0 |
| Longer answer wins | 34/64 (53%) | 0.29 | 26/45 | 15 |
| GPT-4 judge (published MT-Bench judgments) | 42/64 (66%) | 0.48 | 33/45 | 6 |
| **Claude judge, asked twice with answers swapped, kept only when both agree** | **45/64 (70%, CI 58 to 80)** | **0.55** | **35/45** | **6** |
| One human expert vs the other experts | 75% (388/516) | | | |

Full tables, including each order separately: [evals/RESULTS.md](evals/RESULTS.md).

What this shows:

1. **An LLM judge is close to a single human expert, not better.** 70% agreement against a 75% human-to-human ceiling. Treat it as one more reviewer, not as ground truth.
2. **Length is a trap a judge has to be tested for.** On the 18 pairs where experts preferred the shorter answer, "longer wins" got 0 right. The Claude judge picked the human winner 12 times and the longer answer 5 times; GPT-4 10 and 5.
3. **Check position bias.** Swapping the two answers changed the Claude verdict on 3 of 64 pairs (95% consistent). Asking twice and keeping only agreeing verdicts is cheap insurance.
4. **Trust differs by task.** Reasoning 7/8, math, coding and extraction 6/8 each; writing 4/8 and humanities 5/8, with 2 opposite-winner calls each. A judge is safer on checkable answers than on taste. Eight per category is too few to decide alone, which the tool says plainly (see below).
5. **The GPT-4 and Claude rows are not significantly different** on 64 pairs; the confidence intervals overlap heavily.

## Use it on your own agent

1. Hand-label 50 to 100 of your agent's outputs as pairs (`labels.jsonl`: pair, human, category).
2. Run your judge twice, once with the answers swapped (`judge_ab.json`, `judge_ba.json`).
3. `python -m judgecal --truth labels.jsonl --ab judge_ab.json --ba judge_ba.json --min-agree 0.75`

It prints agreement, kappa, position consistency, and per category whether the judge may grade alone (the lower end of the 95% interval clears your bar) or needs a person in the loop.

## Read these numbers honestly

- **The Claude rows are a preview:** two separate Claude agents inside Claude Code each judged all 64 pairs by reading them (one per answer order, so neither saw the other order). Not an API run, so no temperature or prompt-version control.
- **Contamination is possible.** MT-Bench and its judgments have been public since 2023 and may be in any recent model's training data.
- **Truth is thin for some pairs.** 24 of the 64 pairs have a single human vote; the 75% ceiling comes from pairs with 3 or more votes.
- **The GPT-4 verdicts are the published 2023 ones** with ties and inconsistent ties merged into "tie"; they used a different prompt.
- n = 64 overall and 8 per category: good for spotting big problems, not for fine ranking.

## Run it

```bash
pip install -e . pytest
python scripts/prepare.py      # rebuild the 64-pair sample and the prompt files from data/raw
python evals/run_eval.py       # all judges -> evals/RESULTS.md
python -m pytest -q
```

Judge instructions: [JUDGE_PROMPT.md](JUDGE_PROMPT.md). Prompts as the judges saw them: `evals/prompts_ab/`, `evals/prompts_ba/`.

Code: MIT licence. Data: MT-Bench human judgments by LMSYS, CC-BY-4.0. Built by Aliasgar Ahmedali with Claude Code.
