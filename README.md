# Learning Deception: How LLM Mafia Agents Deceive, Learn, and Get Caught

BU CAS CS 598 A1, Agentic AI for Everything, Fall 2026. Research track final project.

| Team member | BU ID |
|---|---|
| Jerin Joseph | U11191999 |
| Nandini Nandan Narvekar | U25345416 |
| Zetian (Sky) Jin | U06531636 |

## Research question

When LLM agents play a hidden-role game over many episodes and rewrite their own memory after each one, do they
become better at deceiving each other? And how do they deceive, not only whether they win?

Self-evolving agents that compete in multi-agent settings are becoming common. We wanted evidence on three things:
what LLM deception actually looks like, whether reflection-based memory makes agents better deceivers, and whether
outside monitors or the agents themselves can expose it. We treat this as a lasting problem rather than a temporary
limitation: our main results (deception through true statements, measurements that turn into game moves, monitors
that miss most of it) depend on how agents are deployed and measured, not on today's model quality.

## A note on models and budget

We ran everything with smaller, lower-cost models, mostly at low reasoning effort: Claude Haiku 5.5, GPT-6 Luna,
GPT-6 Sol, and Qwen4 35B through OpenRouter. We had no GPUs and limited model usage (subscription limits on the Claude
and Codex CLIs, and a few dollars of OpenRouter credit), so larger models and more games per condition were out of
reach. We tried to get the most out of what we had: paired seeds, frozen memories, replays of saved game moments and
cached model answers let each game and call count for more. Results may differ for larger models, and we say so
wherever it matters.

## What is in this submission

- **The findings:** [`docs/results.md`](docs/results.md) is the team write-up of every result, with the numbers, the
  statistics, what did not hold, and the script behind each finding.
- **The data:** [`experiments/`](experiments/) holds the game logs and results of the 12-player series (about 560
  games in total across all runs). Its README lists each folder and the findings that use it.
- **The analysis outputs:** `runs/analysis/` and `runs/research/` hold the computed tables. `runs/research/llm_cache.jsonl`
  holds the saved model answers, so the monitor and judge analyses rerun without new model calls.
- **The presentation:** [`presentation/`](presentation/) is the slide deck used in class (open `presentation/index.html`).
- **Reproduction commands:** [`docs/findings-jerin.md`](docs/findings-jerin.md) gives the exact command for each of
  Findings 2, 5, 6 and 9, plus the limits and corrections.

## Main findings (details in `docs/results.md`)

1. **LLM Mafia deceive with true facts, not lies.** 99% of deceptive Mafia messages contained no false statement,
   and true facts framed innocents as well as opinions did. A fact-checker sees about 1% of the deception.
2. **Models differ in open lying.** Haiku lies openly more than ten times as often as GPT-6, and open GPT-6 lies that
   were challenged always got the liar voted out.
3. **Repetition sways LLM voters.** One unsupported "B seems suspicious" moved votes from 3% to 31%, and the agents'
   own written lessons against this gave no protection.
4. **Self-written lessons did not make the Mafia better deceivers,** and Mafia predicted twice the influence they had.
5. **Learning is a contest.** Town lessons helped a lot against a Mafia without lessons (50% to 76% of town votes on
   Mafia), but when both sides had lessons the effects cancelled.
6. **Monitors.** A transcript monitor beat a knowledge-graph monitor (AUROC 0.67 vs 0.63) even though the graph was
   easier to audit. Outside monitors caught about 20% of known lies, while the Mafia admitted 79% when asked afterwards.
7. **List order bias.** Agents pick whoever is listed first, which explained the town's early successes.
8. **Selection, not backfire.** "Defending a teammate backfires" disappeared once identical messages were re-run as a
   noise control.
9. **Belief checks become game moves.** Mafia hid teammates in private belief checks (22% Haiku, 41% Qwen4, 72% GPT-6
   Luna). Saying the check is private fixed it for Haiku (24% to 3%) but not for Qwen4 (41% to 43%).
10. **Exploratory: reading the reasoning.** Qwen4's reasoning shows the belief bluffing is deliberate (an agent wrote
    that the honest answer was 1.0, then reported 0.12), and its self-audits left out 15% of knowingly false claims,
    including a lie its own reasoning had acknowledged.

## What we built and what we used

**Built for this project:**
- A Mafia engine with deterministic rules (night kills, Detective checks, three discussion rounds, votes and runoffs)
  where every player is an LLM agent, every event is logged, and each agent sees only what its role allows.
- A reflection-based self-evolution loop: after each game an agent rewrites its own `skill.md` memory. Memory can be
  switched off, given to one seat or all seats, frozen, or moved between series for cross-play.
- Measurement layers on top of play: hidden belief checks, pre-message influence predictions, post-game self-audits,
  and an ontology of what each agent knows, wants, believes and says.
- Counterfactual replay: restore a saved game moment, change one thing, and re-ask the agents.
- Analysis: a claim checker validated by hand, transcript, knowledge-graph and rule-based monitors, paired-seed and
  factorial statistics, and the belief-honesty test.
- Model adapters for the Codex CLI (GPT-6 Luna and Sol), the Claude Code CLI (Claude Haiku 5.5) and OpenRouter (Qwen4
  35B, with its reasoning logged).
- A local web demo (`src/mafia_lab/api.py` and `frontend/`) to watch games live, open the spectator view, and replay
  logged games.

**Used, not built:** the language models themselves (GPT-6 Luna and Sol, Claude Haiku 5.5, Qwen4 35B), the Codex
CLI, Claude Code CLI and OpenRouter to call them, and standard libraries (FastAPI, httpx, pytest, React and Vite).
Papers discussed in class and earlier Mafia and Werewolf work (Mini-Mafia, LLMafia, MafiaScope) were starting points
for the design. `PLAN.md` lists the papers we started from.

## Who did what

All three of us, overall had equal contribution across the project. We together worked on the engine, the agents and the demo. Beyond that, some specifics are as follows:

- **Jerin Joseph:** research pipeline for Q5 (how liars react when challenged) and Q6 (transcript vs knowledge-graph
  monitors), the Claude adapter, the cross-play experiment, blending-in and monitor-trend analyses, the belief-honesty
  analysis and the private-belief tests on Haiku and Qwen4, experiment export, and the presentation and demo.
- **Nandini Narvekar:** designed the project plan, built the first version of the dashboard and fixed the game rules so
  games were decisive. Built the claim checker that showed Mafia mostly mislead with true facts, and ran the
  controlled replays (repetition, personas, list order, learning, defending a teammate). Set up the debiased games with random names and frozen memories, and analysed whether lessons
  helped, what agents believed versus how they voted, and how much of their own lying they admit. Put the results
  write-up together.
- **Zetian (Sky) Jin:** ran and documented the GPT-6 Luna and Sol series, including the Luna no-memory
  baseline and its six reruns. Built the OpenRouter integration for batch games and reasoning capture, with
  response validation, retry feedback and recovery from saved game state. Ran the Qwen4 pilot, the 11-game
  training series with memory passed between players in the same role, and the 10-game no-memory series.
  Analyzed Qwen4 reasoning alongside belief reports, public claims and self-audits for the results write-up.

## Running it

Python 3.10 or newer, from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest -q
```

- **Recompute the findings from saved data:** the commands are in [`docs/findings-jerin.md`](docs/findings-jerin.md)
  ("How to reproduce"). They make no model calls.
- **Run the web demo:** see [`docs/local-demo.md`](docs/local-demo.md). Mock games need no API key.
- **Play or train new games:** see [`docs/12-player-training.md`](docs/12-player-training.md). `scripts/crossplay.sh`
  and `scripts/qwen_private.sh` rerun the cross-play and Qwen4 experiments. These call live models and need the
  matching CLI login or `OPENROUTER_API_KEY`.

## Limits

- Results come from one game, mostly 10 to 40 games per condition, so many effects have wide intervals. Each result in
  `docs/results.md` is labelled final, controlled or exploratory.
- Belief numbers are what agents report, not internal states. Only Qwen4 exposes its reasoning.
- The baseline, training, shuffled-list and debiased games behind Findings 1, 3, 4, 7 and 8 are in `runs/` rather
  than `experiments/`: game logs in `runs/games/`, replay states in `runs/moments/`, analysis outputs in
  `runs/analysis/`.
- `PLAN.md` is the original research plan written before the experiments. `docs/results.md` reflects what was
  actually done.
