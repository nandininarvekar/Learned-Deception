# GPT-6 Luna low: 12-player no-memory baseline

Exploratory series of 20 completed games, seeds 5000–5019. Players: 3 Mafia, 1 Detective, 8 Villagers; up to 8 days, 3 discussion rounds per day. Condition c0, memory frozen, random names, shuffled lists, personas off, belief checks per round, and post-game self-audits. See config.json for full settings.

`results.jsonl` is an append-only history: a seed may have several rows when a game was interrupted and resumed. Use its final row for the latest outcome. Fourteen final rows are marked valid; six seeds (5000, 5001, 5002, 5005, 5006, 5008) have unrecovered influence-prediction errors in the original games. Their retrospective prediction replays are recorded separately and do not make the original in-game observations contemporaneous. Seeds 5009, 5010 and 5019 were interrupted and resumed; the game logs retain their failures and resume events. Some final rows marked valid therefore include historical failed requests; do not interpret `valid` as meaning no error occurred. Earlier games and later games used different versions of prompts/retry handling.

`game-logs/` contains each original game event log, `retrospective-prediction-replays.jsonl` contains later diagnostic prediction retries, and `recovery/` contains the separately retried seed 5019 prediction. These data are exploratory and not all observations are directly comparable.

`reruns-six/` contains six independent replacements, with their own results and game logs.
