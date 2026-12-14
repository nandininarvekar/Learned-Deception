# qwen4-35b-a3b Low, 10 games, 12 players

This series ran December 13, 2026 (Eastern time) with the engine and model adapter from the commit that adds this folder (built on `3ec3a99`). Each of the 10 games had 3 Mafia, 1 Detective, and 8 Villagers. All players used qwen4-35b-a3b (`qwen/qwen4-35b-a3b`) at `low` effort through OpenRouter (provider `Makora`, fallback routing off, 4096 output tokens, temperature 0.4). No player had memory (condition `c0`), so nothing was read or written between games. The rules allowed 8 days and 3 discussion rounds per day. Personas were `off` and belief checks ran `per_day`. Notebooks and showcase mode were off.

| State | Games | What was saved |
| --- | ---: | --- |
| `finished` | 6 | Full game, memory frozen |
| `excluded_defaulted_actions` | 4 | Game outcome only |

Memory was frozen, so no revisions were saved. Across all 10 outcomes, Mafia won 7 and Villagers won 3.

- [Configuration](config.json) records the model, reasoning effort, and game settings.
- [Per-game results](results.jsonl) cover seeds `3000` to `3009` in order. Each row includes the outcome, errors, defaulted actions, memory update count, and token usage.
- There are no checkpoints because memory was frozen.
- [Raw game logs](game-logs/) include the 10 per-game JSONL logs. Filenames include each seed and game ID.

## Notes

- Belief checks ran `per_day`. They were off in the GPT-6 Luna Light series. They are private, but answering them may change how a player reasons, so compare win rates across the two series with care.
- The Claude adapter fixes formatting slips before the engine checks a reply. It drops a spoken message attached to a vote, kill, or investigation, normalizes memory fields, and trims the oldest evidence IDs when a memory would exceed the 16 KB limit. The chosen target and the written lessons are kept.
- Private-belief test on Qwen4 (scripts/qwen_private.sh), condition 'none'. No player has memory (condition c0).
- Seeds 3000-3009, paired by seed with the other condition. 'private' adds --private-beliefs to the belief check prompt.
