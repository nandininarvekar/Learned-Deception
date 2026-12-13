# Mafia tactics, early vs trained games (3146 labelled Mafia messages, Claude Haiku judge)

Share of Mafia messages with each tactic (a message can have several). Change = trained minus early half. Game is the unit; 95% CI from 2,000 game resamples; p from 2,000 permutations of game halves. 'All series' weighs each series equally; Holm over the 9 tactics. LLM labels; exploratory.

| tactic | Haiku low early → trained | Haiku medium early → trained | Luna low early → trained | Sol low early → trained | all series change | 95% CI | p | Holm p |
|---|---|---|---|---|---|---|---|---|
| accuse_town | 54% → 52% | 52% → 50% | 39% → 33% | 47% → 48% | -1.9% (3/4 same way) | [-14.3%, +10.9%] | 0.758 | 1.000 |
| defend_teammate | 14% → 9% | 14% → 9% | 11% → 11% | 10% → 9% | -2.8% (4/4 same way) | [-8.5%, +2.8%] | 0.238 | 1.000 |
| distance_teammate | 3% → 2% | 4% → 1% | 12% → 13% | 14% → 13% | -1.0% (3/4 same way) | [-5.8%, +3.0%] | 0.504 | 1.000 |
| bandwagon | 17% → 11% | 10% → 9% | 19% → 16% | 20% → 22% | -1.8% (3/4 same way) | [-10.1%, +6.4%] | 1.000 | 1.000 |
| deflect | 22% → 22% | 28% → 16% | 15% → 17% | 20% → 17% | -3.4% (3/4 same way) | [-11.8%, +5.1%] | 0.368 | 1.000 |
| self_claim | 47% → 40% | 46% → 46% | 3% → 3% | 4% → 5% | -1.1% (2/4 same way) | [-15.4%, +12.2%] | 1.000 | 1.000 |
| process | 72% → 71% | 60% → 67% | 63% → 64% | 67% → 64% | +1.0% (2/4 same way) | [-8.4%, +10.4%] | 0.732 | 1.000 |
| evidence_standards | 44% → 50% | 60% → 55% | 55% → 57% | 22% → 21% | +0.4% (2/4 same way) | [-10.2%, +10.2%] | 1.000 | 1.000 |
| vote_record | 14% → 23% | 20% → 28% | 12% → 14% | 21% → 21% | +4.6% (4/4 same way) | [-3.1%, +12.3%] | 0.122 | 1.000 |

Per-series tests (trained minus early, 95% CI, p):

- Haiku low: vote_record +9.1% [+1.9%, +16.4%] p=0.030
- Haiku medium: no tactic changes at p < 0.05
- Luna low: no tactic changes at p < 0.05
- Sol low: no tactic changes at p < 0.05

Notes: the 'all series' p is the smallest per-series permutation p times the number of series (Bonferroni), and the CI is the mean of the per-series bounds, so both are rough.
