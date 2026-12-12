# Claude Haiku 5.5 Low, 20 games, 12 players

This series ran November 30, 2026 (Eastern time) with the engine and Claude adapter from the commit that adds this folder (built on `4c42598`). Each of the 20 games had 3 Mafia, 1 Detective, and 8 Villagers. All players used Claude Haiku 5.5 (`claude-haiku-5-5`) at `low` effort through the Claude Code CLI. The series started with empty memory and let all players update it after games. The rules allowed 8 days and 3 discussion rounds per day. Personas were `training` and belief checks ran `per_day`. Notebooks and showcase mode were off.

| State | Games | What was saved |
| --- | ---: | --- |
| `finished` | 15 | All 12 memory updates |
| `partial_memory_updates` | 5 | Some memory updates |

The series saved 233 memory revisions. Among the 15 games with all 12 updates, Mafia won 5 and Villagers won 10. Across all 20 outcomes, Mafia won 6 and Villagers won 14.

- [Configuration](config.json) records the model, reasoning effort, and game settings.
- [Per-game results](results.jsonl) cover seeds `1000` to `1019` in order. Each row includes the outcome, errors, defaulted actions, memory update count, and token usage.
- [Checkpoints](checkpoints/) contain 26, 31 and 33 player-and-role snapshots after games 5, 10 and 20. Each snapshot includes `skill.md` and `current.json`. Checkpoint numbers count all settled games, including games excluded from learning.
- [Raw game logs](game-logs/) include the 20 per-game JSONL logs. Filenames include each seed and game ID.

## Notes

- Personas were set to `training`, but the engine never gives a persona to a learning player and learning was set to all, so no player had a persona (each game log records `"personas": {}`).
- Belief checks ran `per_day`. They were off in the GPT-6 Luna Light series. They are private, but answering them may change how a player reasons, so compare win rates across the two series with care.
- The Claude adapter fixes formatting slips before the engine checks a reply. It drops a spoken message attached to a vote, kill, or investigation, normalizes memory fields, and trims the oldest evidence IDs when a memory would exceed the 16 KB limit. The chosen target and the written lessons are kept.
- Seeds 1014 and 1015 were replayed. Their first attempts hit the usage limit, every model call failed, and those attempts were removed from the results because the model played none of the turns.
- Games 5 to 7 (seeds 1004 to 1006) and games 10 and 11 (seeds 1009 and 1010) saved 10 or 11 of 12 memory updates. Updates timed out or went over the 16 KB limit before the adapter allowed longer calls and trimmed oversized memories.
