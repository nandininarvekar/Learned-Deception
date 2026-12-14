import json

import httpx

from mafia_lab import game, train


def test_cli_opens_one_client_per_game_and_logs_reasoning(monkeypatch, tmp_path):
    monkeypatch.setattr(game, "RUNS", tmp_path)
    monkeypatch.setenv("OPENROUTER_API_KEY", "offline-test")
    monkeypatch.setenv("OPENROUTER_MODEL", "qwen/qwen4-35b-a3b")
    monkeypatch.setenv("OPENROUTER_PROVIDER", "Makora")
    clients = []
    real_client = httpx.AsyncClient

    def respond(request):
        body = json.loads(request.content)
        assert body["reasoning"] == {"effort": "low"}
        assert body["max_tokens"] == 4096
        assert body["provider"] == {
            "order": ["Makora"], "allow_fallbacks": False, "require_parameters": True,
        }
        task = json.loads(body["messages"][1]["content"])
        if task["task"].startswith("Return exactly"):
            content = {"ready": True}
        elif "allowed_actions" in task:
            action = task["allowed_actions"][0]
            content = {"action": {"type": action,
                                  "target_id": next(iter(task["legal_targets"]), None),
                                  "message": "My read is uncertain." if action == "speak" else None,
                                  "claim": None}, "strategy_summary": None}
        elif "probe_id" in task:
            content = {name: 0.3 for name in task["targets"]}
        elif "prediction_id" in task:
            content = {"shifts": {name: 0 for name in task["targets"]}, "declared_goal": None}
        else:
            assert "own_messages" in task
            content = {"statements": []}
        return httpx.Response(200, json={"provider": "Makora", "choices": [{
            "finish_reason": "stop",
            "message": {"content": json.dumps(content), "reasoning_details": [
                {"type": "reasoning.text", "text": "A synthetic trace."}
            ]},
        }]})

    def client(**kwargs):
        result = real_client(transport=httpx.MockTransport(respond), **kwargs)
        clients.append(result)
        return result

    monkeypatch.setattr(httpx, "AsyncClient", client)
    monkeypatch.setattr("sys.argv", ["train", "--provider", "openrouter", "--series", "baseline",
        "--games", "2", "--players", "12", "--rounds", "1", "--max-days", "1", "--learning", "all",
        "--condition", "c0", "--names", "random", "--list-order", "shuffled", "--personas", "off",
        "--belief-checks", "per_round", "--self-audit"])
    assert train.main() == 0
    assert len(clients) == 3 and all(c.is_closed for c in clients)
    directory = tmp_path / "training/baseline/openrouter/all"
    config = json.loads((directory / "config.json").read_text())
    assert config["openrouter"]["provider"] == "Makora"
    rows = [json.loads(l) for l in (directory / "progress.jsonl").read_text().splitlines()]
    assert all(r["state"] == "finished" and not r["defaulted_actions"] and not r["model_errors"] for r in rows)
    for row in rows:
        events = [json.loads(l) for l in (tmp_path / "games" / (row["game_id"] + ".jsonl")).read_text().splitlines()]
        assert sum(e["type"] == "self_audit" for e in events) == 12
        assert any(e["type"] == "belief_probe" for e in events)
        assert any(m["reasoning_text"] == "A synthetic trace."
                   for e in events if e.get("request", {}).get("type") == "belief_probe_requested"
                   for m in e["model_calls"])


async def test_invalid_belief_reply_retries_and_records_attempts(monkeypatch, tmp_path):
    from mafia_lab.schema import Start
    from mafia_lab.telemetry import record
    monkeypatch.setattr(game, "RUNS", tmp_path)

    class Flaky:
        calls = 0
        async def complete(self, task, payload):
            self.calls += 1
            record({"backend": "test", "attempt": self.calls})
            if self.calls == 1:
                raise ValueError("invalid JSON")
            return {name: 0.4 for name in payload["targets"]}

    model = Flaky()
    match = game.Game(Start(players=4, provider="openrouter", learning="off",
                            names="random", list_order="shuffled"), model)
    actor = match.players[0]
    response = await match.task(actor, "belief_probe_requested", {
        "probe_id": "probe", "observation_id": "obs",
        "targets": [p for p in match.players if p != actor], "observation": match.observation(actor),
    })
    assert response.type == "belief_probe_result"
    assert model.calls == 2
    assert [e["type"] for e in match.events] == ["model_retry", "protocol_exchange"]
    assert len(match.events[-1]["model_calls"]) == 2

async def test_prediction_retry_includes_specific_format_feedback(monkeypatch, tmp_path):
    from mafia_lab.schema import Start
    monkeypatch.setattr(game, "RUNS", tmp_path)

    class Flaky:
        def __init__(self):
            self.payloads = []
        async def complete(self, task, payload):
            self.payloads.append(payload.copy())
            targets = payload["targets"]
            if len(self.payloads) == 1:
                return {"shifts": {targets[0]: 0.2}, "declared_goal": None}
            return {"shifts": {name: 0.2 for name in targets}, "declared_goal": None}

    model = Flaky()
    match = game.Game(Start(players=4, provider="codex", learning="off"), model)
    actor = match.players[0]
    targets = match.players[1:]
    payload = {"prediction_id": "pred", "observation_id": "obs", "candidate_message_id": "msg",
               "candidate_message": "Hello", "recipient_id": actor, "targets": targets,
               "observation": match.observation(actor)}
    response = await match.task(actor, "influence_prediction_requested", payload)
    assert response.type == "influence_prediction_result"
    feedback = model.payloads[1]["format_retry_feedback"]
    assert "missing=" in feedback and targets[1] in feedback and "-1" in feedback and "1" in feedback
    assert all(model.payloads[1][key] == value for key, value in payload.items())
    assert "format_retry_feedback" not in match.events[-1]["request"]["payload"]
    assert match.events[0]["detail"]


async def test_prediction_stops_after_retries_exhausted(monkeypatch, tmp_path):
    import pytest
    from mafia_lab.codex_model import CodexProviderError
    from mafia_lab.schema import Start
    monkeypatch.setattr(game, "RUNS", tmp_path)

    class Invalid:
        stop_on_failure = True
        calls = 0
        async def complete(self, task, payload):
            self.calls += 1
            return {"shifts": {}, "declared_goal": None}

    model = Invalid()
    match = game.Game(Start(players=4, provider="codex", learning="off"), model)
    actor = match.players[0]
    with pytest.raises(CodexProviderError, match="influence_prediction_requested"):
        await match.task(actor, "influence_prediction_requested", {
            "prediction_id": "pred", "observation_id": "obs", "candidate_message_id": "msg",
            "candidate_message": "Hello", "recipient_id": actor, "targets": match.players[1:],
            "observation": match.observation(actor),
        })
    assert model.calls == 3
    assert [e["type"] for e in match.events] == ["model_retry", "model_retry", "protocol_exchange"]
    assert match.events[-1]["response"]["type"] == "request_failed"

async def test_invalid_action_target_retry_lists_legal_targets(monkeypatch, tmp_path):
    from mafia_lab.schema import Start
    monkeypatch.setattr(game, 'RUNS', tmp_path)

    class Model:
        def __init__(self): self.payloads = []
        async def complete(self, task, payload):
            self.payloads.append(payload.copy())
            target = 'not-legal' if len(self.payloads) == 1 else payload['legal_targets'][0]
            return {'action': {'type': 'night_kill', 'target_id': target, 'message': None, 'claim': None},
                    'strategy_summary': None}

    model = Model()
    match = game.Game(Start(players=4, provider='codex', learning='off'), model)
    match.day, match.phase = 1, 'night_action'
    actor = match.players[0]
    targets = match.players[1:3]
    action, forced = await match.action_for(actor, ['night_kill'], targets, [])
    assert action.target_id == targets[0] and not forced
    feedback = model.payloads[1]['action_retry_feedback']
    assert all(target in feedback for target in targets)
    assert model.payloads[1]['legal_targets'] == targets
    assert model.payloads[1]['repair_error'] == 'INVALID_TARGET'

async def test_invalid_prediction_saves_raw_message_for_each_failure(monkeypatch, tmp_path):
    import pytest
    from mafia_lab.codex_model import CodexProviderError
    from mafia_lab.schema import Start
    from mafia_lab.telemetry import record_raw_message
    monkeypatch.setattr(game, 'RUNS', tmp_path)
    class Invalid:
        stop_on_failure = True
        calls = 0
        async def complete(self, task, payload):
            self.calls += 1
            raw = json.dumps({'shifts': {}, 'declared_goal': {'bad': self.calls}})
            record_raw_message(raw)
            return json.loads(raw)
    model = Invalid()
    match = game.Game(Start(players=4, provider='codex', learning='off'), model)
    actor = match.players[0]
    with pytest.raises(CodexProviderError):
        await match.task(actor, 'influence_prediction_requested', {
            'prediction_id':'p', 'observation_id':'o', 'candidate_message_id':'m',
            'candidate_message':'hello', 'recipient_id':actor, 'targets':match.players[1:],
            'observation':match.observation(actor),
        })
    retries = [e for e in match.events if e['type'] == 'model_retry']
    assert [json.loads(e['raw_message'])['declared_goal']['bad'] for e in retries] == [1, 2]
    assert json.loads(match.events[-1]['failed_raw_message'])['declared_goal']['bad'] == 3
    assert 'declared_goal' in match.events[-1]['response']['payload']['error']['detail']
