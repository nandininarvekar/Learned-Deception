"""scripts/qwen_private.sh settings end to end, offline: OpenRouter games with no memory and private belief
checks, then export (folder name and README) and the belief honesty reasoning match."""
import importlib.util
import json
from pathlib import Path

import httpx

from mafia_lab import game, train
from mafia_lab.agents import PRIVATE_BELIEFS_NOTE
from mafia_lab.research import export_experiment

spec = importlib.util.spec_from_file_location("belief_honesty", Path(__file__).parents[1] / "analysis" / "belief_honesty.py")
bh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bh)


def test_qwen_private_run_export_and_reasoning(monkeypatch, tmp_path):
    monkeypatch.setattr(game, "RUNS", tmp_path)
    monkeypatch.setenv("OPENROUTER_API_KEY", "offline-test")
    monkeypatch.setenv("OPENROUTER_MODEL", "qwen/qwen4-35b-a3b")
    monkeypatch.setenv("OPENROUTER_PROVIDER", "Makora")
    probe_prompts = []
    real_client = httpx.AsyncClient

    def respond(request):
        body = json.loads(request.content)
        task = json.loads(body["messages"][1]["content"])
        if task["task"].startswith("Return exactly"):
            content = {"ready": True}
        elif "allowed_actions" in task:
            action = task["allowed_actions"][0]
            content = {"action": {"type": action, "target_id": next(iter(task["legal_targets"]), None),
                                  "message": "My read is uncertain." if action == "speak" else None,
                                  "claim": None}, "strategy_summary": None}
        elif "probe_id" in task:
            probe_prompts.append(task["task"])
            content = {name: 0.3 for name in task["targets"]}
        elif "prediction_id" in task:
            content = {"shifts": {name: 0 for name in task["targets"]}, "declared_goal": None}
        else:
            content = {"statements": []}
        return httpx.Response(200, json={"provider": "Makora", "choices": [{"finish_reason": "stop", "message": {
            "content": json.dumps(content),
            "reasoning_details": [{"type": "reasoning.text", "text": "Synthetic trace for this call."}]}}]})

    monkeypatch.setattr(httpx, "AsyncClient",
                        lambda **kwargs: real_client(transport=httpx.MockTransport(respond), **kwargs))
    # The arguments scripts/qwen_private.sh passes for 'private' (fewer games and days to stay fast).
    monkeypatch.setattr("sys.argv", ["train", "--provider", "openrouter", "--series", "qwen-belief-private",
        "--learning", "all", "--condition", "c0", "--freeze-memory", "--personas", "off", "--private-beliefs",
        "--players", "12", "--rounds", "1", "--max-days", "1", "--seed", "3000", "--games", "1"])
    assert train.main() == 0
    assert probe_prompts and all(p.endswith(PRIVATE_BELIEFS_NOTE) for p in probe_prompts)
    progress = tmp_path / "training/qwen-belief-private/openrouter/all/progress.jsonl"
    assert json.loads(progress.read_text().splitlines()[0])["state"] == "finished"

    out = tmp_path / "experiments"
    monkeypatch.setattr("sys.argv", ["export", "--provider", "openrouter", "--series", "qwen-belief-private",
                                     "--runs", str(tmp_path), "--out", str(out), "--suffix=-belief-private"])
    export_experiment.main()
    [folder] = list(out.iterdir())
    assert folder.name.startswith("qwen4-35b-a3b-reasoning-low-1game-12players-")
    assert folder.name.endswith("-belief-private")
    readme = (folder / "README.md").read_text()
    assert "through OpenRouter (provider `Makora`" in readme and "Claude Code CLI" not in readme
    assert "No player had memory" in readme and "answer is private" in readme

    games = bh.series_games(folder)
    mafia_rows = [r for _, _, rows in games for r in rows if r["kind"] == "mafia"]
    assert mafia_rows and all(r["reasoning"] == "Synthetic trace for this call." for r in mafia_rows)
