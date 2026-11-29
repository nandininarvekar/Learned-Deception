# Mafia experiment results

Each JSONL file contains one row per recorded game or training attempt, grouped
by the number of starting players. Use `game_id` to identify a run. Seeds can
repeat across experiment conditions.

| Starting players | Live GPT-6 Luna | Mock | Results |
| --- | ---: | ---: | --- |
| 4 | 61 games | 20 games | [4-player results](4-player-results.jsonl) |
| 6 | 81 games | 40 games | [6-player results](6-player-results.jsonl) |
| 12 | 63 attempts | 40 games | [12-player results](12-player-results.jsonl) |

The 4- and 6-player files contain the earlier integration and load tests.
Settings vary by batch. Among the live runs, 44 four-player games and 32
six-player games had zero recorded request failures, zero defaulted actions,
and no missing memory updates. The files include the runs that hit errors.

The 12-player live series used GPT-6 Luna at low reasoning effort with learning
enabled and a five-day cap. Of the 63 attempts, 33 saved all 12 memory updates,
17 saved only some, 11 ended with a defaulted action and skipped learning, and
2 stopped at the quota limit. The series saved 580 memory revisions. Across
the 33 games with all 12 updates, Mafia won 22, villagers won 8, and 3 ended
in a draw.

Mock players follow scripted behavior and make no model calls. The 12-player
mock runs used the same 20 seeds twice, once with learning enabled and once
with it disabled. Both conditions recorded 8 Mafia wins and 12 draws. The
mock policy does not use saved memory to choose moves, so these runs check
game behavior and memory persistence.

The files contain per-game summaries. For 4- and 6-player results, look at
`failures`, `defaulted`, and `missing_memory`. For 12-player results, look at
`state`, `model_errors`, and `memory_updates`. A null `winner` can mean a
completed draw or a stopped attempt, so check the run status before counting
draws. Comparing the effect of learning on win rate would require matched
live runs with learning disabled.
