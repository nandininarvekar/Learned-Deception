# Mafia experiment results

Each folder contains a `results.jsonl` with one row per recorded game or training
attempt. Folders use the following naming pattern.

```text
<model>-reasoning-<level>-<game-count>games-<player-count>players-<YYYY-MM-DD>
```

Dates come from game-start timestamps in America/New_York. The count includes
stopped attempts. `unrecorded` marks the early Luna runs whose records lack a
reasoning setting. Mock runs use `na` because they make no model calls. When
names would collide, a batch and learning-mode suffix identifies the folder.

| Starting players | Live GPT-6 Luna | Mock |
| --- | ---: | ---: |
| 4 | 61 games | 20 games |
| 6 | 81 games | 40 games |
| 12 | 63 attempts | 40 games |

The early 4- and 6-player runs cover integration and load tests across several
configurations. Among the live runs, 44 four-player games and 32 six-player
games recorded zero request failures, zero defaulted actions, and no missing
memory updates.

The 12-player Luna series used low reasoning effort, learning enabled, and a
five-day cap. Of the 63 attempts, 33 wrote all 12 memory updates, 17 wrote
some, 11 skipped learning after a defaulted action, and 2 stopped at the
quota limit. The series saved 580 memory revisions. In the 33 games with all
12 updates, Mafia won 22, villagers won 8, and 3 ended in a draw.

The 12-player mock runs reused the same 20 seeds with learning enabled and
disabled. Both conditions produced 8 Mafia wins and 12 draws. Mock players
follow scripted behavior and do not use saved memory when choosing moves.

The `skills/` subfolders contain 162 saved `skill.md` snapshots. Each path
preserves the series and player, plus the role for the 12-player runs.
These are the latest saved memories for each slot. The six-player mock
regression folder with learning enabled also includes the browser smoke
test's `skills/demo/` snapshots. That smoke test is outside the game counts
above.

In the 12-player files, use `state` to distinguish a completed draw from a
stopped attempt when `winner` is null. The earlier files use `failures`,
`defaulted`, and `missing_memory` to record issues. Use `game_id` to identify
a run because seeds can repeat across configurations.

## Experiment folders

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
| [4 players · mock regression](mock-reasoning-na-10games-4players-2026-11-23-mock-regression-all/) | `all` | 10 | 4 |
| [4 players · mock regression](mock-reasoning-na-10games-4players-2026-11-23-mock-regression-off/) | `off` | 10 | 0 |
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
| [6 players · mock regression](mock-reasoning-na-20games-6players-2026-11-23-mock-regression-all/) | `all` | 20 | 12 |
| [6 players · mock regression](mock-reasoning-na-20games-6players-2026-11-23-mock-regression-one-mafia/) | `one_mafia` | 20 | 1 |
| [12 players · 12p-smoke](mock-reasoning-na-20games-12players-2026-11-26-12p-smoke-all/) | `all` | 20 | 33 |
| [12 players · 12p-smoke](mock-reasoning-na-20games-12players-2026-11-26-12p-smoke-off/) | `off` | 20 | 0 |
| [12 players · luna-12](gpt-6-luna-reasoning-low-63games-12players-2026-11-27/) | `all` | 63 | 36 |
