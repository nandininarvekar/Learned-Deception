# Qwen low role-memory training, 11 games

Exploratory 12-player Qwen training through OpenRouter Makora, low reasoning, maximum 4096 output tokens, random names, shuffled player lists, personas off, belief checks each round and self-audit. Three Mafia, one Detective and eight Villagers, up to eight days and three discussion rounds per day.

Seeds 4000–4010 completed. Seed 4000 began without memory. From seed 4001 each participant received a distinct memory from a player with the same role in the preceding completed game. Prompt, retry and empty-content recovery behavior changed during this series. Interrupted games were resumed and original errors and resume events remain in logs. The append-only results file contains failure and completion records for some seeds. The final-memory directory is the end-of-training checkpoint. Training games are not independent fixed-memory evaluation games.

## Reproducing these runs

The exported game logs, results and final memory checkpoint support offline verification. The game settings
for this series are documented above. This export has no standalone `config.json`.

The observed runs used local runner code that is absent from the current repository. That code assigned
one previous-game memory to each player within the same role and could recover a complete, valid action
JSON object from the provider's reasoning field when the answer field was empty. The latter path is
recorded as `model_calls[].action_source` in the logs. The checked-in engine stores memory by player name
or seat and role and parses actions from the normal answer field. Running the checked-in scripts therefore
does not recreate this training setup.
