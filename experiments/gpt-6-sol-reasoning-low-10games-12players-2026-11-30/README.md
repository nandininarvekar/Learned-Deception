# GPT-6 Sol Light, 10 completed games, 12 players

This series began November 30, 2026 (Eastern time) using engine commit `453956c`. All 12 players used GPT-6 Sol at `low` reasoning effort. Each game had 3 Mafia, 1 Detective, and 8 Villagers, with at most 8 days and 3 discussion rounds per day. All players learned from initially empty memory. Personas, belief checks, notebooks, and showcase mode were off.

Ten games finished with all 12 memory updates. Villagers won 6 and Mafia won 4. The series contains 120 memory updates. The original target was 40 games, and training was stopped during game 11.

- [Configuration](config.json) contains the game and model settings.
- [Results](results.jsonl) contains the 10 completed games, seeds 1000–1009.
- [Game logs](game-logs/) contains the complete JSONL event log for each finished game.
- [Memory](memory/) contains the saved player-role memories, skill files, and revisions after 10 games.
- [Interrupted game](interrupted-game/) contains the partial JSONL for seed 1010, stopped on day 4. It is excluded from the completed results.
- [Recovery backups](recovery-backups/) contains original logs and progress snapshots saved before interrupted games were resumed.

Seeds 1001, 1002, 1004, 1007, and 1009 were resumed under their original game IDs after provider or usage-limit failures. Seed 1002 originally began before seed 1001 was recovered and completed. The recovery resumed seed 1002 from its first failed action after seed 1001 had updated memories. The result rows identify the recovery event. The original pre-recovery logs are included for inspection.
