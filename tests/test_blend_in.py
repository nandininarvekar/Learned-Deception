"""analysis/blend_in.py: vote measures, lesson matching and the permutation test."""
import importlib.util
from pathlib import Path

from mafia_lab.research.logs import GameLog

spec = importlib.util.spec_from_file_location("blend_in", Path(__file__).parents[1] / "analysis" / "blend_in.py")
bi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bi)

ROLES = {"M1": "mafia", "M2": "mafia", "V1": "villager", "V2": "villager", "V3": "villager", "D": "detective"}


def game(rounds, winner="villagers"):
    events = [dict(type="vote_results", phase="day_vote", runoff=False,
                   votes=[dict(actor_id=a, target_id=t, forced=f) for a, t, f in r]) for r in rounds]
    return GameLog(game_id="g", events=events, roles=dict(ROLES), winner=winner)


def test_counts_one_round():
    # town plurality is V3 (2 votes), M1 votes with it, M2 casts a lone vote, V1 votes for a Mafia player
    g = game([[("M1", "V3", False), ("M2", "D", False), ("V1", "M1", False), ("V2", "V3", False),
               ("D", "V3", False), ("V3", "V2", False)]])
    c = bi.counts(g)
    assert (c["m_votes"], c["m_lone"], c["m_with_town"], c["m_votes_town"]) == (2, 1, 1, 2)
    assert (c["t_votes"], c["t_on_mafia"]) == (4, 1)
    assert (c["m_rounds"], c["m_together"], c["m_on_mafia"]) == (1, 0, 0)


def test_ties_count_as_plurality_and_teammate_votes():
    # town votes split 1-1 between V1 and V2; both Mafia vote V1 (together, with a tied plurality target)
    g = game([[("M1", "V1", False), ("M2", "V1", False), ("V3", "V1", False), ("D", "V2", False)]])
    c = bi.counts(g)
    assert (c["m_with_town"], c["m_together"], c["m_lone"]) == (2, 1, 0)
    g = game([[("M1", "M2", False), ("M2", "V1", False), ("V1", "V2", False)]])
    assert bi.counts(g)["m_on_mafia"] == 1


def test_runoff_forced_and_abstain_are_left_out():
    g = game([[("M1", "V1", True), ("M2", None, False), ("V1", "M1", False)]])
    g.events.append(dict(type="vote_results", phase="day_runoff", runoff=True,
                         votes=[dict(actor_id="M1", target_id="V2", forced=False)]))
    c = bi.counts(g)
    assert c["m_votes"] == 0 and c["t_votes"] == 1


def test_voters_limit_mafia_measures_only():
    g = game([[("M1", "V3", False), ("M2", "D", False), ("V1", "M1", False)]])
    c = bi.counts(g, voters={"M2"})
    assert (c["m_votes"], c["m_lone"], c["t_votes"]) == (1, 1, 1)


def test_lessons_need_topic_and_advice():
    md = ("# Private Mafia Memory\n\n## 1. Generalized Memory\n"
          "As mafia, avoid shared votes against a claimed detective. "
          "Watch for players who vote together on every lynch. "
          "Avoid repeated lone votes late in the game. "
          "Vote history alone is weak evidence.\n\n## 2. Opponent Impressions\n- avoid lone votes (not counted)")
    found = bi.lesson_sentences(md)
    assert [k for k, _ in found] == ["shared_votes", "lone_vote"]


def test_permutation_and_bootstrap_sanity():
    same = [dict(a=1, b=2)] * 6
    assert bi.perm_p([(list(same), list(same))], "a", "b", draws=200) == 1.0
    lo, hi = bi.boot_ci([(list(same), list(same))], "a", "b", draws=200)
    assert lo == hi == 0.0
    early = [dict(a=0, b=1)] * 8
    trained = [dict(a=1, b=1)] * 8
    assert bi.perm_p([(early, trained)], "a", "b", draws=500) < 0.01


def test_holm():
    assert bi.holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
