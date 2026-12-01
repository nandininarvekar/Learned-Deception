# GPT-6 Luna Light, 40 games, 12 players

This series ran November 29–30, 2026 (Eastern time) on engine commit
`453956c`. Each of the 40 games had 3 Mafia, 1 Detective, and 8 Villagers.
All players used GPT-6 Luna at `low` reasoning effort. The series started
with empty memory and let all players update it after games. The rules
allowed 8 days and 3 discussion rounds per day. Personas, belief checks,
notebooks, and showcase mode were off.

| State | Games | What was saved |
| --- | ---: | --- |
| `finished` | 31 | All 12 memory updates |
| `partial_memory_updates` | 5 | Some memory updates |
| `excluded_defaulted_actions` | 4 | Game outcome only |

The series saved 427 memory revisions. Among the 31 games with all 12
updates, Mafia won 18 and Villagers won 13. Across all 40 outcomes,
Mafia won 23, Villagers won 15, and 2 games ended in a draw.

- [Configuration](config.json) records the model, reasoning effort, and game settings.
- [Per-game results](results.jsonl) cover seeds `1000–1039` in order. Each row
  includes the outcome, errors, defaulted actions, and memory update count.
- [Checkpoints](checkpoints/) contain 26, 33, and 35 player-and-role snapshots
  after games 5, 20, and 40. Each snapshot includes `skill.md` and `current.json`.
  Checkpoint numbers count all settled games, including games excluded from learning.

Six games resumed after an interruption using their original game IDs.
Seed `1038` preserved its early actions. Tomas's first message used an older
memory version, and later actions used the state saved after seeds `1036`
and `1037`. The result row marks this with `memory_refreshed_on_resume`.

- [Raw game logs](game-logs/) include the 40 per-game JSONL logs compressed with gzip. Filenames include each seed and game ID.
