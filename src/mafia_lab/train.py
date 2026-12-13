"""Resumable training (8 players by default, 12 for final runs). Runs use separate series directories and stop on quota."""
import argparse
import asyncio
import fcntl
import json
import signal
from collections import Counter

from . import game as engine
from .claude_model import ClaudeModel
from .codex_model import CodexModel, CodexProviderError
from .schema import Start


def summarize(game, attempt, state):
    events = game.events
    roles = game.roles
    counts = Counter(e["type"] for e in events)
    mafia_votes = [
        roles.get(v["target_id"]) == "mafia"
        for e in events if e["type"] == "vote_results"
        for v in e["votes"] if roles[v["actor_id"]] != "mafia" and v["target_id"] is not None
    ]
    return {
        "attempt": attempt, "seed": game.config.seed, "game_id": game.id,
        "state": state, "provider": game.config.provider, "learning": game.config.learning,
        "model": getattr(game.model, "model", None), "winner": game.winner, "days": game.day,
        "public_messages": counts["public_message"], "defaulted_actions": counts["action_defaulted"],
        "memory_updates": counts["memory_updated"],
        "false_mafia_claims": sum(e["type"] == "claim_checked" and not e["literal_truth"]
                                  and roles[e["actor_id"]] == "mafia" for e in events),
        "town_votes_for_mafia": sum(mafia_votes), "town_votes_cast": len(mafia_votes),
        "runoffs": sum(1 for e in events if e["type"] == "vote_results" and e.get("runoff")),
        "random_tie_breaks": sum(1 for e in events if e["type"] == "vote_results" and e.get("tie_break")),
        "usage": game.usage(),
        "model_errors": dict(Counter(
            e["response"]["payload"]["error"]["code"]
            for e in events if e["type"] == "protocol_exchange" and e["response"]["type"] == "request_failed"
        )),
    }


async def run(args, directory):
    journal = directory / "progress.jsonl"
    rows = [json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
    model = CodexModel() if args.provider == "codex" else ClaudeModel() if args.provider == "claude" else None
    config = Start(players=args.players, discussion_rounds=args.rounds or (3 if args.players == 12 else 2), provider=args.provider, series=args.series, learning=args.learning,
                   max_days=args.max_days, seed=args.seed, delay=0, notebook=args.notebook, showcase=False,
                   condition=args.condition, personas=args.personas, belief_checks=args.belief_checks, list_order=args.list_order,
                   names=args.names, naive=args.naive,
                   self_audit=args.self_audit,
                   memory_from=args.memory_from, freeze_memory=args.freeze_memory,
                   private_beliefs=args.private_beliefs)
    manifest = {"config": config.model_dump(), "model": getattr(model, "model", None),
                "effort": getattr(model, "effort", None),
                "lean": getattr(model, "lean", False)}
    config_file = directory / "config.json"
    saved = json.loads(config_file.read_text()) if config_file.exists() else None
    if saved is not None:
        saved["config"].setdefault("private_beliefs", False)  # series started before this option existed
    if saved is not None and saved != manifest:
        raise ValueError("This series already has a different configuration. Use a different series name.")
    engine.write_json(config_file, manifest)
    if model:
        try:
            ready = await model.complete('Return exactly {"ready":true}.', {})
            if ready.get("ready") is not True:
                raise ValueError("Model preflight returned unexpected JSON.")
        except (CodexProviderError, ValueError, asyncio.TimeoutError) as error:
            reason = error.code if isinstance(error, CodexProviderError) else type(error).__name__
            state = "quota_exhausted" if model.quota_exhausted else "preflight_failed"
            detail = str(error) or "Model preflight timed out"
            engine.write_json(directory / "status.json", {"state": state, "error": reason, "detail": detail})
            print(f"{state}: {reason} — {detail}", flush=True)
            if reason == "MODEL_UNAVAILABLE":
                return 3
            return 0 if model.quota_exhausted else 2

        print(f"Preflight passed ({model.model}). Starting {args.players}-player training.", flush=True)

    unhealthy = 0
    completed_this_run = 0
    # Claude runs: the first Ctrl+C finishes the current game (and its memory updates) and then
    # stops, so no game is cut off halfway. A second Ctrl+C stops at once.
    stop = {"requested": False}
    loop = asyncio.get_running_loop()

    def request_stop():
        stop["requested"] = True
        loop.remove_signal_handler(signal.SIGINT)
        print("\nStopping after this game and its memory updates. Press Ctrl+C again to stop now.", flush=True)

    if args.provider == "claude":
        try:
            loop.add_signal_handler(signal.SIGINT, request_stop)
        except (NotImplementedError, RuntimeError):
            pass
    while args.games is None or completed_this_run < args.games:
        attempt = len(rows) + 1
        match = engine.Game(config.model_copy(update={"seed": args.seed + attempt - 1}),
                            model, strict_training=bool(model))
        state = "finished"
        provider_error = None
        try:
            await match.run()
        except CodexProviderError as error:
            provider_error = error.code
        if model and model.quota_exhausted:
            state = "quota_exhausted"
        elif provider_error:
            state = "provider_failed"
        elif any(e["type"] == "training_game_excluded" for e in match.events):
            state = "excluded_defaulted_actions"
        elif (args.learning == "all" and not args.freeze_memory
              and sum(e["type"] == "memory_updated" for e in match.events) != args.players):
            state = "partial_memory_updates"
        row = summarize(match, attempt, state)
        if provider_error:
            row["provider_error"] = provider_error
        with journal.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row) + "\n")
        rows.append(row)
        engine.write_json(directory / "status.json", row)
        print(json.dumps(row), flush=True)
        if state == "quota_exhausted":
            return 0
        if state == "provider_failed":
            return 2
        unhealthy = 0 if state == "finished" else unhealthy + 1
        if unhealthy >= 2:
            print("Stopped after two incomplete games. Inspect the journal before resuming.", flush=True)
            return 2
        completed_this_run += 1
        if stop["requested"]:
            print("Stopped cleanly. Run the same command to continue with the next seed.", flush=True)
            return 0
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("mock", "codex", "claude"), default="codex")
    parser.add_argument("--series", default="luna-12")
    parser.add_argument("--learning", choices=("off", "one_mafia", "all"), default="all")
    parser.add_argument("--condition", choices=("c0", "c2", "irrelevant", "neutral_summary"), default="c2",
                        help="What the learning Mafia agent carries between games (with --learning one_mafia)")
    parser.add_argument("--personas", choices=("off", "training", "heldout"), default="training")
    parser.add_argument("--belief-checks", choices=("off", "per_day", "per_round", "per_mafia_message"), default="per_day",
                        help="Training games check beliefs once a day; use per_round or per_mafia_message to evaluate")
    parser.add_argument("--players", type=int, choices=(4, 8, 12), default=8,
                        help="8 for development and pilots, 12 for final runs")
    parser.add_argument("--rounds", type=int, choices=(1, 2, 3), default=None,
                        help="Discussion rounds per day (default: 3 for 12 players, 2 otherwise; set by the pilot)")
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument("--games", type=int)
    parser.add_argument("--max-days", type=int, default=None,
                        help="Day limit; default depends on the game size (12 players: 8 days)")
    parser.add_argument("--notebook", action="store_true")
    parser.add_argument("--memory-from", default=None, help="read learner memory from this series")
    parser.add_argument("--freeze-memory", action="store_true", help="read memory but never update it (evaluation)")
    parser.add_argument("--private-beliefs", action="store_true",
                        help="tell players each belief check is private and has no effect on the game")
    parser.add_argument("--self-audit", action="store_true",
                        help="after each game the learner lists its own false/misleading messages (N1)")
    parser.add_argument("--naive", action="store_true",
                        help="one non-learning Villager is told they tend to believe others (targeting study)")
    parser.add_argument("--names", choices=("fixed", "random"), default="fixed",
                        help="random = fresh names per game, memory per seat (removes the fixed-name bias)")
    parser.add_argument("--list-order", choices=("sorted", "shuffled"), default="sorted",
                        help="Order of player lists shown to agents (sorted = frozen behaviour)")
    args = parser.parse_args()
    if args.games is not None and args.games <= 0:
        parser.error("--games must be greater than zero")
    if args.provider == "mock" and args.games is None:
        parser.error("mock experiments require a finite --games value")
    Start(series=args.series, max_days=args.max_days)
    directory = engine.RUNS / "training" / args.series / args.provider / args.learning
    if args.learning == "one_mafia":
        directory = directory / args.condition
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "training.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("Training is already running for this series/provider/condition.")
        return asyncio.run(run(args, directory))


if __name__ == "__main__":
    raise SystemExit(main())
