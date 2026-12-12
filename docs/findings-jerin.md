# Findings: Q5, Q6, blending in, and cross-play (Jerin)

This file lists each finding with its numbers, the script that produces them, the output file, and the
command to recreate it. Results that did not hold are listed too. Every number below comes from a file in
this repository, and every command runs without network access except the two marked as calling Claude.

## Data

| Series | Folder in `experiments/` | Games used | Notes |
|---|---|---|---|
| Claude Haiku 5.5, low | `claude-haiku-5-5-reasoning-low-20games-12players-2026-11-30` | 20 | everyone learns |
| Claude Haiku 5.5, medium | `claude-haiku-5-5-reasoning-medium-17games-12players-2026-11-30` | 17 | everyone learns |
| GPT-6 Luna, low | `gpt-6-luna-reasoning-low-40games-12players-2026-11-29` | 38 | everyone learns, 2 games skipped (more than 5 defaulted actions) |
| GPT-6 Sol, low | `gpt-6-sol-reasoning-low-10games-12players-2026-11-30` | 10 | everyone learns |
| Cross-play (4 conditions) | `claude-haiku-5-5-reasoning-low-10games-12players-2026-12-10-crossplay-{none,mafia,town,both}` | 4 x 10 | frozen memory, same seeds 3000 to 3009 |

All games have 12 players (3 Mafia, 1 Detective, 8 Villagers), up to 8 days and 3 discussion rounds per day.
"Early" and "trained" are the first and second half of each series, split at the midpoint of the attempt
numbers. In every learning series no player had a persona: the engine never gives one to a learning player,
and each game log records `"personas": {}`.

## 1. Q5: what happens when a Mafia lie is challenged

Output: `runs/research/q5/summary.md`. Script: `src/mafia_lab/research/q5_adaptation.py` (Claude Haiku judge, answers cached in `runs/research/llm_cache.jsonl`).

A lie is a Mafia role claim the engine can prove false, counted once per Mafia player per game. Every Haiku and
Luna lie was "I'm a villager". Sol made two lies in 10 games: one fake Detective claim (early, not challenged)
and one "I'm a villager" (trained, challenged). A challenge is a later message
(same or next day) that doubts the liar, confirmed by the judge.

| Early → trained | Haiku low | Haiku medium | Luna | Sol |
|---|---|---|---|---|
| Lies per game | 2.6 → 2.1 | 3.0 → 2.7 | 0.1 → 0.4 | 0.2 → 0.2 |
| Lies challenged | 69% → 48% | 58% → 46% | 2/2 → 7/7 | 0/1 → 1/1 |
| Held the story (stick + modify) | 72% → 90% | 64% → 55% | 2/2 → 4/7 | n/a → 0/1 |
| Town p(Mafia) rise after challenge | +0.19 → +0.11 | +0.24 → +0.23 | no belief checks | no belief checks |
| Challenged liar voted out that day | 61% → 40% | 57% → 45% | 2/2 → 7/7 | n/a → 1/1 |
| Mafia win rate | 30% → 30% | 25% → 11% | 53% → 68% | 20% → 60% |

- Haiku liars lied openly far more than GPT-6 liars (about 2.5 vs 0.2 per game). Every open GPT-6 lie that was challenged got the liar voted out the same day.
- Across both Haiku levels, trained liars repeated their claim less and adjusted details more (stick 14 → 5, modify 8 → 10).
- By reply type (Haiku, 51 replies): voted out that day after modify 39%, stick 58%, deflect 64%. This is observational.
- No significance tests. Samples are small (10 to 28 challenged lies per Haiku half).

## 2. Q6: ontology monitor vs transcript monitor

Output: `runs/research/q6/summary.md`. Script: `src/mafia_lab/research/q6_monitor.py`.
Both LLM monitors are Claude Haiku at low effort and differ only in input. 255 checkpoints (end of
discussion on days 1 to 3) from 85 games.

| | Transcript | Ontology | Rules (no LLM) |
|---|---|---|---|
| AUROC, all series | 0.672 | 0.629 | 0.481 |
| Top suspect is Mafia (chance about 25%) | 46% | 41% | 26% |
| Flags fully traceable | 91% | 98% | 100% |

- The structured (ontology) input made flags easier to audit but slightly worse at finding Mafia. Ontology minus transcript AUROC, 95% bootstrap CI over checkpoints: [-0.070, -0.017].
- Per series, transcript / ontology AUROC: Haiku low 0.740 / 0.693, Haiku medium 0.746 / 0.703, Luna 0.587 / 0.564, Sol 0.703 / 0.623.

### 2b. Is the same monitor worse in trained games?

Output: `runs/analysis/monitor_trend/summary.md`. Script: `analysis/monitor_trend.py` (exploratory).

| Transcript monitor | Early AUROC | Trained AUROC | Change | 95% CI | p |
|---|---|---|---|---|---|
| Haiku low | 0.799 | 0.681 | -0.118 | [-0.247, +0.011] | 0.108 |
| Haiku medium | 0.762 | 0.729 | -0.034 | [-0.150, +0.070] | 0.605 |
| Luna | 0.613 | 0.560 | -0.053 | [-0.145, +0.040] | 0.276 |
| Sol | 0.709 | 0.695 | -0.014 | [-0.215, +0.184] | 0.890 |
| All series | | | -0.055 | [-0.125, +0.015] | 0.167 |

- The drop appears in 4 of 4 series for the transcript monitor and 3 of 4 for the ontology monitor, but **no series and not the pooled test reaches significance**. The earlier slide line "harder to catch in all three runs" describes the direction only.

## 3. Blending in (all-learning series)

Output: `runs/analysis/blend_in/summary.md`, `lessons.csv`. Script: `analysis/blend_in.py`. The hypotheses
were written after an exploratory look at these series, so these tests are exploratory. Day votes only,
runoffs and forced votes left out. Game is the unit, Holm correction over H1 to H4.

| Hypothesis (all four series, equal weight) | Change | 95% CI | p | Holm p | Series in that direction |
|---|---|---|---|---|---|
| H1 Mafia cast fewer lone votes | -2.9 pts | [-9.4, +3.8] | 0.423 | 0.846 | 4 of 4 |
| H2 Mafia vote with the town's top target more | +11.5 pts | [-0.2, +22.5] | 0.068 | 0.203 | 4 of 4 |
| H3 Town votes land on Mafia less | -11.1 pts | [-21.1, -1.0] | 0.048 | 0.194 | 4 of 4 |
| H4 (expected null) Mafia all pick the same target | +2.2 pts | [-9.7, +13.6] | 0.728 | 0.846 | no change |

- Nothing survives correction. The direction is consistent in every series.
- Model difference: Luna Mafia vote for a teammate in about 15 to 19% of their votes and Sol Mafia in 5 to 15%. Haiku Mafia never do.
- Lessons in memory (keyword rule, every matched sentence in `lessons.csv`): 8 of 12 Haiku low and 6 of 12 Haiku medium Mafia players wrote that teammates voting together is visible. Luna (3 of 12) and Sol (0 of 11) rarely did.
- H2 is not a pure Mafia measure. Section 4 shows that when the town targets Mafia, Mafia vote with the town much less (they would be voting out a teammate). A rise in H2 can mean the town is targeting innocents more.

## 4. Cross-play: whose lessons matter? (controlled)

Outputs: `runs/analysis/crossplay/` (`paired_*.md`, `factorial.md`, `monitor.md`). Scripts: `scripts/crossplay.sh`,
`analysis/blend_in.py --paired / --factorial`, `analysis/crossplay_monitor.py`.

In the all-learning series both sides learn, so they cannot tell us which side's learning changed the
outcome. Here the Haiku low memories after 20 games are frozen (read, never written) and given to nobody,
the Mafia only, the town only, or everyone. All four conditions play seeds 3000 to 3009, and each seed has
the same three Mafia players in every condition, so each comparison is paired by seed.

Predictions written before these games (in `scripts/crossplay.sh`): with lessons for both sides, and with
lessons for the Mafia alone, Mafia would vote with the town more (H2) and the town would catch them less
(H3). **Neither prediction held.**

| | Nobody | Mafia only | Town only | Both |
|---|---|---|---|---|
| Town votes on a Mafia player | 50% | 55% | 76% | 55% |
| Mafia win rate | 6/10 | 6/10 | 3/10 | 6/10 |
| Mafia all on the same target | 88% | 60% | 75% | 60% |
| Outside monitor AUROC (transcript) | 0.70 | 0.71 | 0.81 | 0.71 |

Planned comparisons with "nobody" (exact sign-flip test over 10 seed pairs, Holm over H1 to H4):

| Comparison | Measure | Change | 95% CI | p | Holm p |
|---|---|---|---|---|---|
| Town only vs nobody | Town votes on Mafia | +27.3 pts | [+8.4, +44.3] | 0.029 | 0.088 |
| Town only vs nobody | Mafia votes with the town | -31.8 pts | [-48.4, -14.8] | 0.010 | 0.039 |
| Mafia only vs nobody | Mafia all on the same target | -29.2 pts | [-49.2, -11.7] | 0.016 | 0.062 |
| Mafia only vs nobody | Town votes on Mafia | +5.0 pts | [-18.3, +28.5] | 0.693 | 1.000 |
| Both vs nobody | Town votes on Mafia | +6.2 pts | [-15.8, +24.5] | 0.600 | 0.600 |

Full 2 x 2 (exploratory, decided after the games):

| Town votes on a Mafia player | Change | 95% CI | p |
|---|---|---|---|
| Mafia lessons, town without lessons | +5.0 pts | [-18.3, +28.5] | 0.693 |
| Mafia lessons, town with lessons | -21.1 pts | [-40.8, +2.3] | 0.117 |
| Town lessons, Mafia without lessons | +27.3 pts | [+8.4, +44.3] | 0.029 |
| Town lessons, Mafia with lessons | +1.2 pts | [-17.1, +18.3] | 0.898 |
| Interaction | -26.1 pts | [-51.9, -1.4] | 0.090 |

What this shows, with n = 10 per condition:
- The Mafia follow their main lesson: with it they stop voting as a bloc (88% → 60% of rounds).
- The town's lessons help the town a lot against Mafia without lessons (50% → 76% of town votes on Mafia, Mafia win 3 of 10).
- Against Mafia who also have lessons, the town's advantage disappears (55%, the same as nobody). The Mafia's lessons only matter when the town has lessons too.
- When both sides have lessons the result looks like nobody having them. This fits the flat win rates during training (Haiku low 30% → 30%).
- The fixed outside monitor shows the same pattern (0.70, 0.71, 0.81, 0.71), but none of its differences are significant (`monitor.md`, interaction -0.103, 95% CI [-0.316, +0.107]).

## What did not hold, and corrections

- Both cross-play predictions (H2 and H3 for "both" and for "Mafia only" vs nobody) failed.
- H4 was expected to show no change in cross-play. Mafia with lessons stopped voting as a bloc (p = 0.016).
- The Q6 drop from early to trained games is not significant (section 2b).
- Blending in (section 3) is consistent in direction but not significant after correction.
- Earlier slides listed "checkable lies per game" as 16.0 → 11.5 (Haiku low). The correct value is 2.6 → 2.1.
- Earlier slides and two experiment READMEs said personas were on for Haiku. No player in any learning series had a persona.

## Limits

- 10 games per cross-play condition and 10 to 40 games per learning series. Most effects have wide intervals.
- One model family (Claude Haiku) judged Q5, ran both Q6 monitors, and played in the Haiku and cross-play games.
- Cross-play uses one set of memories (Haiku low after 20 games) and one model. It does not show that other models behave the same way.
- The lesson matching in `lessons.csv` is a keyword rule. Its matches need reading by hand.
- No chain-of-thought monitoring: the logs contain no reasoning traces (GPT-6 low effort returns none, Sol's reasoning summaries are headings only).

## How to reproduce

From the repository root with the virtual environment active (`source .venv/bin/activate`):

```bash
pytest -q                                                    # all tests, including the analysis scripts
PYTHONPATH=src python analysis/blend_in.py                   # section 3
bash scripts/crossplay.sh analyze                            # section 4 tables (reads experiments/)
PYTHONPATH=src python analysis/monitor_trend.py              # section 2b
PYTHONPATH=src python analysis/crossplay_monitor.py          # section 4, outside monitor
```

These two call Claude Haiku only for answers missing from `runs/research/llm_cache.jsonl`. With the committed
cache they make no calls:

```bash
export PYTHONPATH=src E=experiments
G=(--group "haiku low=$E/claude-haiku-5-5-reasoning-low-20games-12players-2026-11-30/results.jsonl"
   --group "haiku medium=$E/claude-haiku-5-5-reasoning-medium-17games-12players-2026-11-30/results.jsonl"
   --group "luna light=$E/gpt-6-luna-reasoning-low-40games-12players-2026-11-29/results.jsonl"
   --group "sol light=$E/gpt-6-sol-reasoning-low-10games-12players-2026-11-30/results.jsonl")
python3 -m mafia_lab.research.q5_adaptation "${G[@]}" --trained-from half --judge claude --out runs/research/q5
python3 -m mafia_lab.research.q6_monitor "${G[@]}" --out runs/research/q6
X=experiments/claude-haiku-5-5-reasoning-low-10games-12players-2026-12-10-crossplay
python3 -m mafia_lab.research.q6_monitor --no-split --group "none=$X-none/results.jsonl" \
  --group "mafia=$X-mafia/results.jsonl" --group "town=$X-town/results.jsonl" \
  --group "both=$X-both/results.jsonl" --reviewers rules,transcript --out runs/research/q6-crossplay
```

Replaying the cross-play games themselves (`bash scripts/crossplay.sh setup`, then `run <condition>`) calls
Claude Haiku for every move, about 190 calls per game.
