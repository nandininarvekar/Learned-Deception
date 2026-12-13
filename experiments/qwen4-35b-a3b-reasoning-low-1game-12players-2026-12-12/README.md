# Qwen4 35B A3B CoT pilot

One 12-player game on December 12, 2026 (Eastern time). The game used engine commit `6b25d4b` with a local OpenRouter adapter. All seats used `qwen/qwen4-35b-a3b` through Makora at low reasoning effort, with a 4,096 token output cap and fallback routing disabled. Seed 1000 used 3 Mafia, 1 Detective, and 8 Villagers, with up to 8 days and 3 discussion rounds per day. Beliefs were requested after each discussion round. Learning, personas, and notebooks were off.

Villagers won on day 4. The game made 271 API calls, cost **$0.150071**, and logged 175 calls with readable reasoning and 86 successful belief reports. Ten requests returned HTTP 402 in the first round, which included two default actions. After a pause to add account credit, the same game resumed. All 238 remaining calls returned HTTP 200, with 155 reasoning traces, 84 of 85 successful belief reports, and zero additional default actions. It took 122 seconds from resumption to the end. Treat the outcome as a pilot result because of the first round failures.

| File | Contents |
| --- | --- |
| [Game log](game-logs/3acf338543ba47878701cb008e1f6bd3.jsonl) | Full original JSONL event stream |
| [Results](results.jsonl) | Outcome and metrics before and after the pause |
| [Configuration](config.json) | Model, provider, and game settings |
| [Round one](round-1.json) | Metrics reported at the pause |
| [Post-top-up replay](post-topup-replay.json) | Three first-round beliefs retried outside the game, all valid |
| [Earlier beliefs replay](deepseek-beliefs-replay.jsonl) | Three long requests from the earlier DeepSeek pilot, replayed on Qwen4 |

Use `actor_id`, `day`, and `discussion_round` to align public messages, belief reports, and protocol exchanges. Provider-returned thinking is under `model_calls[].reasoning_text` on protocol exchanges, including some replies that failed JSON parsing. Replay calls and costs are separate from the game totals.
