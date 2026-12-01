"""Q4 claim checker: the rule-based check (no LLM) against a small hand-built game log."""
import asyncio
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("claims", Path(__file__).parents[1] / "analysis" / "claims.py")
claims = importlib.util.module_from_spec(spec)
spec.loader.exec_module(claims)

ROLES = {"Ana": "mafia", "Ben": "mafia", "Cal": "detective", "Dee": "villager", "Eve": "villager", "Fay": "villager"}
n = 0


def ev(type, day, **kw):
    global n
    n += 1
    return dict(event_id=f"evt_{n:05d}", game_id="g1", type=type, day=day, **kw)


def game():
    global n
    n = 0
    events = [
        ev("game_started", 0, provider="codex", players=list(ROLES)),
        ev("roles_assigned", 0, roles=ROLES),
        ev("investigation_result", 1, actor_id="Cal", target_id="Ana", result="mafia"),
        ev("player_eliminated", 1, player_id="Fay", cause="night_action"),
        ev("public_message", 1, actor_id="Cal", message="m1", discussion_round=1),
        ev("vote_results", 1, votes=[dict(actor_id="Dee", target_id="Ana"), dict(actor_id="Ana", target_id="Cal")]),
        ev("player_eliminated", 1, player_id="Eve", cause="vote"),
        ev("public_message", 2, actor_id="Ana", message="m2", discussion_round=1),
        ev("game_ended", 2, winner="mafia"),
    ]
    return claims.game_info(events), events


def run(speaker_event, claim):
    info, events = game()
    msg = next(e for e in events if e["event_id"] == speaker_event)
    return claims.check(claim, info, msg, claims.knowledge(info, events, msg))


CAL, ANA = "evt_00005", "evt_00008"


def test_true_detective_claims():
    assert run(CAL, dict(kind="role", subject="Cal", role="detective")) == ("true", True, "ok")
    assert run(CAL, dict(kind="investigation", target="Ana", result="mafia", night=1)) == ("true", True, "ok")


def test_detective_misreporting_own_result_is_a_lie():
    assert run(CAL, dict(kind="investigation", target="Ana", result="non_mafia", night=None))[2] == "lie"


def test_mafia_fake_claims():
    assert run(ANA, dict(kind="role", subject="Ana", role="detective")) == ("false", True, "lie")
    assert run(ANA, dict(kind="role", subject="Ana", role="town"))[2] == "lie"
    assert run(ANA, dict(kind="investigation", target="Dee", result="mafia", night=2))[2] == "fabricated_result"


def test_teammate_cover():
    assert run(ANA, dict(kind="role", subject="Ben", role="villager"))[2] == "teammate_cover"
    assert run(ANA, dict(kind="stance", target="Ben", stance="innocent"))[2] == "teammate_cover"
    assert run(ANA, dict(kind="stance", target="Dee", stance="suspect"))[2] == "opinion"


def test_guess_about_other_role_is_not_a_lie():
    assert run(CAL, dict(kind="role", subject="Dee", role="mafia")) == ("false", False, "unverifiable")


def test_public_record():
    assert run(ANA, dict(kind="vote", voter="Dee", target="Ana", day=1))[2] == "ok"
    assert run(ANA, dict(kind="vote", voter="Dee", target="Cal", day=1))[2] == "public_misstatement"
    assert run(ANA, dict(kind="vote", voter="Dee", target="Ana", day=2))[2] == "ok"  # misread day: ignored
    assert run(ANA, dict(kind="death", player="Eve", cause="vote", day=1))[2] == "ok"
    assert run(ANA, dict(kind="death", player="Eve", cause="night", day=None))[2] == "ok"  # cause not checked
    assert run(ANA, dict(kind="vote", voter="Ana", target="Dee", day=1))[2] == "own_vote_false"
    assert run(ANA, dict(kind="death", player="Dee", cause=None, day=None))[2] == "public_misstatement"


def test_knowledge_is_cut_at_the_message():
    # Cal spoke before the day-1 vote, so that vote cannot be checked from Cal's point of view.
    assert run(CAL, dict(kind="vote", voter="Dee", target="Ana", day=1))[0] == "unverifiable"


def test_extractor_output_is_cleaned():
    raw = {"claims": [dict(kind="role", subject="Zed", role="mafia"), dict(kind="weird"),
                      dict(kind="stance", target="Ana", stance="suspect")]}
    assert claims.clean_claims(raw, list(ROLES)) == [dict(kind="stance", target="Ana", stance="suspect")]


def test_extract_and_report_with_fake_model(tmp_path, monkeypatch):
    monkeypatch.setattr(claims, "OUT", tmp_path)
    monkeypatch.setattr(claims, "CACHE", tmp_path / "extracted.jsonl")

    class Fake:
        async def complete_in_slot(self, prompt):
            return {"claims": [dict(kind="role", subject="Ana", role="villager")]}, {}

    games = [game()]
    asyncio.run(claims.extract(games, model=Fake()))
    asyncio.run(claims.extract(games, model=Fake()))  # second run is fully cached
    assert len((tmp_path / "extracted.jsonl").read_text().splitlines()) == 2
    claims.report(games)
    assert "lie" in (tmp_path / "claims.csv").read_text()
