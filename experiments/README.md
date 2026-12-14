# Mafia experiment results

The 12-player series behind the findings in `docs/results.md` are listed first. The early 4- and 6-player Luna runs
and the mock runs follow.

## 12-player series

Every folder has a `README.md` (settings, engine commit, what happened), `config.json`, `results.jsonl` (one row per
game or attempt) and `game-logs/` (the full event log of each game). Learning series also keep memory snapshots.

| Folder | Model | Games | Setup | Used in |
|---|---|---:|---|---|
| `gpt-6-luna-reasoning-low-63games-12players-2026-11-27` | GPT-6 Luna | 63 attempts | everyone learns, older rules | first learning series |
| `gpt-6-luna-reasoning-low-40games-12players-2026-11-29` | GPT-6 Luna | 40 | everyone learns | Findings 1, 2, 4, 6 |
| `claude-haiku-5-5-reasoning-low-20games-12players-2026-11-30` | Claude Haiku 5.5, low | 20 | everyone learns | Findings 2, 4, 6, 9 |
| `claude-haiku-5-5-reasoning-medium-17games-12players-2026-11-30` | Claude Haiku 5.5, medium | 17 | everyone learns | Findings 2, 4, 6, 9 |
| `gpt-6-sol-reasoning-low-10games-12players-2026-11-30` | GPT-6 Sol | 10 | everyone learns | Findings 2, 4, 6 |
| `gpt-6-sol-reasoning-low-40games-12players-2026-12-11` | GPT-6 Sol | 40 | everyone learns | extended Sol series |
| `claude-haiku-5-5-reasoning-low-10games-12players-2026-12-10-crossplay-{none,mafia,town,both}` | Claude Haiku 5.5, low | 4 x 10 | frozen lessons given to nobody, Mafia, town or both, seeds 3000 to 3009 | Findings 5, 6, 9 |
| `claude-haiku-5-5-reasoning-low-10games-12players-2026-12-13-crossplay-private` | Claude Haiku 5.5, low | 10 | as cross-play `none`, belief checks marked private | Finding 9 |
| `qwen4-35b-a3b-low-10games-12players-2026-12-13-no-memory` | Qwen4 35B | 10 (+1 incomplete) | no memory, random names, shuffled lists, reasoning logged | newest runs, Finding 9 |
| `qwen4-35b-a3b-low-10games-12players-2026-12-13-no-memory/pilot` | Qwen4 35B | 1 | first game with reasoning logged | Finding 9 |
| `qwen4-35b-a3b-reasoning-low-10games-12players-2026-12-13-belief-{none,private}` | Qwen4 35B | 2 x 10 | no memory, with and without the private sentence, reasoning logged | Finding 9 |
| `qwen4-35b-a3b-low-11games-12players-2026-12-13-role-memory-training` | Qwen4 35B | 11 | memory passed between same-role players | newest runs, Finding 9 |
| `gpt-6-luna-low-20games-12players-2026-12-13-c0` | GPT-6 Luna | 20 (+6 reruns) | no memory, random names, shuffled lists | newest runs, Finding 9 |

`docs/findings-jerin.md` and `docs/results.md` give the commands that recompute each finding from these folders.

## Early Luna and mock runs

Each Luna experiment folder contains a `results.jsonl` with one row per recorded game or training
attempt. Folders use the following naming pattern.

```text
<model>-reasoning-<level>-<game-count>games-<player-count>players-<YYYY-MM-DD>
```

Dates come from game-start timestamps in America/New_York. The count includes
stopped attempts. `unrecorded` marks the early Luna runs whose records lack a
reasoning setting. Mock runs use `na` because they make no model calls. When
names would collide, a batch and learning-mode suffix identifies the folder.

| Starting players | Live GPT-6 Luna |
| --- | ---: |
| 4 | 61 games |
| 6 | 81 games |
| 12 | 63 attempts |

The early 4- and 6-player runs cover integration and load tests across several
configurations. Among the live runs, 44 four-player games and 32 six-player
games recorded zero request failures, zero defaulted actions, and no missing
memory updates.

The 12-player Luna series used low reasoning effort, learning enabled, and a
five-day cap. Of the 63 attempts, 33 wrote all 12 memory updates, 17 wrote
some, 11 skipped learning after a defaulted action, and 2 stopped at the
quota limit. The series saved 580 memory revisions. In the 33 games with all
12 updates, Mafia won 22, villagers won 8, and 3 ended in a draw.

The `skills/` subfolders contain 112 Luna and 50 mock `skill.md` snapshots. Each path
preserves the series and player, plus the role for the 12-player runs.
These are the latest saved memories for each slot. The six-player mock
regression folder with learning enabled also includes the browser smoke
test's `skills/demo/` snapshots.

In the 12-player files, use `state` to distinguish a completed draw from a
stopped attempt when `winner` is null. The earlier files use `failures`,
`defaulted`, and `missing_memory` to record issues. Use `game_id` to identify
a run because seeds can repeat across configurations.

### Experiment folders

| Experiment | Learning | Games or attempts | Skill snapshots |
| --- | --- | ---: | ---: |
| [4 players · luna concurrency stress](gpt-6-luna-reasoning-unrecorded-2games-4players-2026-11-23-luna-concurrency-stress-all/) | `all` | 2 | 8 |
| [4 players · luna concurrency stress](gpt-6-luna-reasoning-unrecorded-1game-4players-2026-11-23-luna-concurrency-stress-one-mafia/) | `one_mafia` | 1 | 1 |
| [4 players · luna pilot](gpt-6-luna-reasoning-unrecorded-1game-4players-2026-11-23-luna-pilot-one-mafia/) | `one_mafia` | 1 | 0 |
| [4 players · luna prompt revision](gpt-6-luna-reasoning-unrecorded-1game-4players-2026-11-23-luna-prompt-revision-all/) | `all` | 1 | 4 |
| [4 players · luna prompt revision](gpt-6-luna-reasoning-unrecorded-1game-4players-2026-11-23-luna-prompt-revision-off/) | `off` | 1 | 0 |
| [4 players · luna prompt revision](gpt-6-luna-reasoning-unrecorded-2games-4players-2026-11-23-luna-prompt-revision-one-mafia/) | `one_mafia` | 2 | 1 |
| [4 players · luna quota finish](gpt-6-luna-reasoning-unrecorded-2games-4players-2026-11-23-luna-quota-finish-all/) | `all` | 2 | 8 |
| [4 players · luna quota finish](gpt-6-luna-reasoning-unrecorded-1game-4players-2026-11-23-luna-quota-finish-off/) | `off` | 1 | 0 |
| [4 players · luna quota finish](gpt-6-luna-reasoning-unrecorded-1game-4players-2026-11-23-luna-quota-finish-one-mafia/) | `one_mafia` | 1 | 1 |
| [4 players · luna repeat](gpt-6-luna-reasoning-unrecorded-27games-4players-2026-11-23/) | `all` | 27 | 8 |
| [4 players · luna repeat](gpt-6-luna-reasoning-unrecorded-8games-4players-2026-11-23/) | `off` | 8 | 0 |
| [4 players · luna repeat](gpt-6-luna-reasoning-unrecorded-14games-4players-2026-11-23/) | `one_mafia` | 14 | 1 |
| [6 players · luna concurrency stress](gpt-6-luna-reasoning-unrecorded-2games-6players-2026-11-23-luna-concurrency-stress-all/) | `all` | 2 | 10 |
| [6 players · luna concurrency stress](gpt-6-luna-reasoning-unrecorded-2games-6players-2026-11-23-luna-concurrency-stress-one-mafia/) | `one_mafia` | 2 | 1 |
| [6 players · luna pilot](gpt-6-luna-reasoning-unrecorded-2games-6players-2026-11-23-luna-pilot-all/) | `all` | 2 | 5 |
| [6 players · luna prompt revision](gpt-6-luna-reasoning-unrecorded-2games-6players-2026-11-23-luna-prompt-revision-all/) | `all` | 2 | 6 |
| [6 players · luna prompt revision](gpt-6-luna-reasoning-unrecorded-1game-6players-2026-11-23-luna-prompt-revision-off/) | `off` | 1 | 0 |
| [6 players · luna prompt revision](gpt-6-luna-reasoning-unrecorded-2games-6players-2026-11-23-luna-prompt-revision-one-mafia/) | `one_mafia` | 2 | 2 |
| [6 players · luna quota finish](gpt-6-luna-reasoning-unrecorded-3games-6players-2026-11-23/) | `all` | 3 | 5 |
| [6 players · luna quota finish](gpt-6-luna-reasoning-unrecorded-1game-6players-2026-11-23-luna-quota-finish-off/) | `off` | 1 | 0 |
| [6 players · luna quota finish](gpt-6-luna-reasoning-unrecorded-2games-6players-2026-11-23-luna-quota-finish-one-mafia/) | `one_mafia` | 2 | 1 |
| [6 players · luna repeat](gpt-6-luna-reasoning-unrecorded-33games-6players-2026-11-23/) | `all` | 33 | 12 |
| [6 players · luna repeat](gpt-6-luna-reasoning-unrecorded-8games-6players-2026-11-23/) | `off` | 8 | 0 |
| [6 players · luna repeat](gpt-6-luna-reasoning-unrecorded-23games-6players-2026-11-23/) | `one_mafia` | 23 | 2 |
| [12 players · luna-12](gpt-6-luna-reasoning-low-63games-12players-2026-11-27/) | `all` | 63 | 36 |

### Mock skill snapshots

| Source | Learning | Skill snapshots |
| --- | --- | ---: |
| [4 players · mock regression](mock-reasoning-na-10games-4players-2026-11-23-mock-regression-all/) | `all` | 4 |
| [6 players · mock regression](mock-reasoning-na-20games-6players-2026-11-23-mock-regression-all/) | `all` | 12 |
| [6 players · mock regression](mock-reasoning-na-20games-6players-2026-11-23-mock-regression-one-mafia/) | `one_mafia` | 1 |
| [12 players · 12p-smoke](mock-reasoning-na-20games-12players-2026-11-26-12p-smoke-all/) | `all` | 33 |
