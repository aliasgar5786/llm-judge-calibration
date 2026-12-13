# Two-minute demo script

1. **The problem (15 s).** "Everyone grades their agents with an LLM judge. Almost nobody checks the judge. I checked one against human experts on public data."
2. **The setup (20 s).** Open a prompt file in evals/prompts_ab: a question, two answers. Experts voted; the judge reads the same file. Then the same pair swapped in prompts_ba.
3. **The headline (30 s).** RESULTS.md: Claude judge 70% vs a 75% human-to-human ceiling; GPT-4 66%; "longer wins" 53%.
4. **The two biases (30 s).** Length: when experts preferred the shorter answer, length-wins got 0 of 18. Position: 3 of 64 verdicts flipped when answers were swapped, so ask twice.
5. **What I would do at a company (25 s).** Hand-label 100 outputs, run `python -m judgecal`, let the judge grade alone only in categories where it clears the bar (here: checkable tasks like reasoning and code), keep people on tone and writing.
