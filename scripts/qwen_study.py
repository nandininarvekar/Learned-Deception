"""Run Qwen training, then paired frozen-memory and no-memory evaluations."""
import asyncio
from collections import Counter
import json
import os
from pathlib import Path
import time

from mafia_lab import game as engine
from mafia_lab.agents import Model, take_reasoning
from mafia_lab.schema import Start
from mafia_lab.train import summarize

MODEL = "qwen/qwen4-35b-a3b"
PROVIDER = "Makora"
SERIES = "qwen4-training-20"
BASE = Path("runs/qwen4-study")
BASE.mkdir(parents=True, exist_ok=True)
if not os.environ.get("OPENROUTER_API_KEY"):
    raise SystemExit("Set OPENROUTER_API_KEY in the environment before running this study.")
os.environ["OPENROUTER_MODEL"] = MODEL
os.environ["OPENROUTER_PROVIDER"] = PROVIDER


def config(series, seed, condition="c2", memory_from=None, freeze=False):
    return Start(seed=seed, series=series, provider="openrouter", players=12, max_days=8,
                 discussion_rounds=3, learning="all", condition=condition, memory_from=memory_from,
                 freeze_memory=freeze, personas="off", names="random", list_order="shuffled",
                 belief_checks="per_round", self_audit=True, notebook=False, showcase=False, delay=0)


async def one(group, seed):
    settings = config(SERIES if group == "training" else "qwen4-" + group, seed,
                      condition="c0" if group == "baseline" else "c2",
                      memory_from=SERIES if group == "frozen" else None, freeze=group != "training")
    model = Model(effort="low", max_tokens=4096)
    match = engine.Game(settings, model, strict_training=False)
    started = time.monotonic()
    error = None
    try:
        await match.run()
    except Exception as exc:
        error = type(exc).__name__
    row = summarize(match, seed, "failed" if error else "finished")
    row.update(group=group, exception=error, elapsed_seconds=round(time.monotonic()-started, 2))
    failures = [e for e in match.events if e.get("response", {}).get("type") == "request_failed"]
    unrecovered = [e for e in failures if e["request"]["type"] != "action_requested"]
    row["recovered_action_errors"] = sum(e["request"]["type"] == "action_requested" for e in failures)
    row["unrecovered_errors"] = len(unrecovered)
    row["valid"] = (not error and not unrecovered and not row["defaulted_actions"]
                    and (group != "training" or row["memory_updates"] == 12))
    with (BASE / (group + ".jsonl")).open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return row


async def main():
    preflight = Model(effort="low", max_tokens=4096)
    try:
        result = await preflight.complete('Return exactly {"ready":true}.', {})
        take_reasoning(result)
        if result.get("ready") is not True:
            raise RuntimeError("Preflight failed")
    finally:
        await preflight.aclose()
    train_dir = engine.RUNS / "training" / SERIES / "openrouter" / "all"
    train_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"config": config(SERIES, 4000).model_dump(), "model": MODEL, "effort": "low",
                "lean": False, "openrouter": {"provider": PROVIDER, "allow_fallbacks": False,
                "max_output_tokens": 4096, "temperature": 0.4}}
    (train_dir / "config.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for seed in range(4000, 4020):
        row = await one("training", seed)
        if not row["valid"]:
            print("Training game has errors; stopped to avoid contaminating later memories.", flush=True)
            return
    for group in ("baseline", "frozen"):
        failed = []
        for seed in range(5000, 5010):
            if not (await one(group, seed))["valid"]:
                failed.append(seed)
        for seed in failed:
            await one(group, seed)
    print("Study finished; exclude invalid rows and their paired games.", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
