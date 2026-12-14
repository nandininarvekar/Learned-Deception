# Qwen no-memory games and pilot

Ten recent 12-player no-memory games completed under seeds 5000, 5001 and 5003–5010. Seed 5002 remains an incomplete attempt after prediction-format errors and is retained for transparency. The separate earlier pilot completed with two default actions and ten credit-related failures.

The pilot used fixed names and alphabetical lists, while the recent games used random names and shuffled lists. Prompts and retry handling also changed. Some recent games were resumed after interruptions, with original failure and recovery events retained. See pilot/README.md and results.jsonl for details.

## Reproducing these runs

[Configuration](config.json), the game logs and the results support offline verification. The original
no-memory runner used local code absent from the current repository. It could recover a complete,
valid action JSON object from the provider's reasoning field when the answer field was empty. These
calls are marked with `model_calls[].action_source` in the logs. The checked-in engine parses actions
from the normal answer field, so a fresh run may handle empty replies differently. Memory matching
did not affect these games because condition `c0` kept memory empty.
