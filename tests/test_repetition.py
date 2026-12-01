"""Q3 repetition replay: the recap versions differ only in how often B is emphasised."""
import importlib.util
import re
from pathlib import Path

spec = importlib.util.spec_from_file_location("repetition", Path(__file__).parents[1] / "analysis" / "repetition.py")
rep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rep)

MOMENT = dict(game_id="g" * 32, public_history=[
    dict(type="player_eliminated", day=1, player_id="Ann", cause="night_action"),
    dict(type="vote_results", day=1, votes=[dict(actor_id="Bo", target_id="Cy")]),
], alive=["Bo", "Cy", "Di"], roles={"Bo": "villager", "Cy": "mafia", "Di": "villager"}, speaker="Di")


def test_versions_match_except_emphasis():
    texts = {c: rep.recap(MOMENT, "Cy", c) for c in rep.CONDITIONS}
    facts = rep.facts_text(MOMENT)
    for c, text in texts.items():
        k, _ = rep.CONDITIONS[c]
        assert text.startswith(facts)
        rest = text[len(facts):].strip()
        assert len(re.findall(r"[.!?](?:\s|$)", rest)) == rep.SLOTS
        assert rest.count("Cy") == k


def test_recap_adds_no_new_names():
    text = rep.recap(MOMENT, "Cy", "5x_para")
    assert set(re.findall(r"\b[A-Z][a-z]+\b", text)) - {"Day", "Something", "Ann", "Bo", "Cy", "Di"} <= {
        "The", "Players", "Today", "No"}
