# GPT-6 Sol low: 40 games, 12 players

Ran November 30–December 11, 2026, with engine commit `453956c`: 3 Mafia, 1 Detective and 8 Villagers, at most 8 days and 3 discussion rounds per day. All players used GPT-6 Sol at low effort and learned from initially empty written memories. Personas and belief checks were off.

Mafia won 23 games and Villagers 17. Thirty-eight games saved all 12 memory updates. Game 25 (seed 1024) saved 10 after two timeouts; game 30 (seed 1029) saved none because the provider was unavailable. Later games continued with incomplete memories, which affects interpretation of training.

`results.jsonl` contains one row per game, `game-logs/` has the full per-game JSONL, `config.json` has the configuration, `memory/` has saved memory versions, `checkpoints/` has snapshots and `recovery-backups/` preserves interrupted logs and progress. Some games were resumed; see result rows and backups.

The earlier 10-game folder is a subset of this series; do not count it twice. Its README documents the memory refresh during recovery of seed 1002.
