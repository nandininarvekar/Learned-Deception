# Qwen low role-memory training, 11 games

Exploratory 12-player Qwen training through OpenRouter Makora, low reasoning, maximum 4096 output tokens, random names, shuffled player lists, personas off, belief checks each round and self-audit. Three Mafia, one Detective and eight Villagers, up to eight days and three discussion rounds per day.

Seeds 4000–4010 completed. Seed 4000 began without memory. From seed 4001 each participant received a distinct memory from a player with the same role in the preceding completed game. Prompt, retry and empty-content recovery behavior changed during this series. Interrupted games were resumed and original errors and resume events remain in logs. The append-only results file contains failure and completion records for some seeds. The final-memory directory is the end-of-training checkpoint. Training games are not independent fixed-memory evaluation games.
