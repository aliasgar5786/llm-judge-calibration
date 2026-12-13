# Judge calibration results

## Results in plain English

- **Headline:** Claude, used as a grader, agreed with human experts **70%** of the time on 64 answer pairs. Humans agree with each other **75%** of the time.
- **What it means:** an AI grader is close to as reliable as a second human on this data, but not everywhere: it was trustworthy on reasoning questions (7 of 8) and weak on writing (4 of 8). The tool tells you, per category, where to trust it.
- **Compared with:** GPT-4 as the grader (published results) agreed **66%**; "pick the longer answer" agreed 53%.
- **Caveat:** 64 pairs from a public dataset; the Claude run is a preview.

Detailed tables follow.

---

64 turn-1 pairs from the public MT-Bench human judgments (8 per category), truth = majority of human expert votes (19 ties). Human ceiling: a single expert agrees with the other experts' majority 388/516 = 75% of the time (leave-one-out, all turn-1 pairs with 3+ votes).

| Judge | Agrees with humans (3-way) | Cohen's kappa | Picks the human winner (decisive pairs) | Opposite winner | 
|---|---|---|---|---|
| Always tie (majority-class floor) | 19/64 (30%, CI 20% to 42%) | 0.00 | 0/45 (0%) | 0 |
| Random | 17/64 (27%, CI 17% to 38%) | -0.10 | 12/45 (27%) | 15 |
| Longer answer wins | 34/64 (53%, CI 41% to 65%) | 0.29 | 26/45 (58%) | 15 |
| GPT-4 judge (published MT-Bench judgments) | 42/64 (66%, CI 53% to 76%) | 0.48 | 33/45 (73%) | 6 |
| Claude judge, original order (preview) | 44/64 (69%, CI 57% to 79%) | 0.53 | 35/45 (78%) | 7 |
| Claude judge, swapped order (preview) | 47/64 (73%, CI 62% to 83%) | 0.60 | 37/45 (82%) | 6 |
| Claude judge, both orders must agree (preview) | 45/64 (70%, CI 58% to 80%) | 0.55 | 35/45 (78%) | 6 |

**Position consistency:** the Claude judge gave the same verdict in both orders on 61/64 pairs (95%).

**Length bias check:** on the 18 pairs where humans preferred the SHORTER answer:

| Judge | Picked the human winner | Picked the longer answer |
|---|---|---|
| Longer answer wins | 0/18 | 15/18 |
| GPT-4 judge (published MT-Bench judgments) | 10/18 | 5/18 |
| Claude judge, both orders must agree (preview) | 12/18 | 5/18 |

**By category (Claude, both orders must agree; n = 8 each, too small to decide alone):**

| Category | Agrees with humans | Opposite winner |
|---|---|---|
| writing | 4/8 | 2 |
| roleplay | 5/8 | 1 |
| reasoning | 7/8 | 0 |
| math | 6/8 | 0 |
| coding | 6/8 | 0 |
| extraction | 6/8 | 0 |
| stem | 6/8 | 1 |
| humanities | 5/8 | 2 |
