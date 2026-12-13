"""names: fixed keeps the frozen cohort; random draws fresh names per game and keys memory by seat."""
import json

from mafia_lab import game as engine
from mafia_lab.schema import Start


def make(names, seed=2000, learning="off", **kw):
    return engine.Game(Start(players=12, provider="mock", learning=learning, seed=seed, names=names, **kw))


def test_fixed_is_default_and_unchanged():
    assert Start(players=12).names == "fixed"
    assert make("fixed").players == list(engine.COHORTS[12])


def test_random_names_vary_by_seed_and_are_reproducible():
    a, b = make("random", 2000), make("random", 2001)
    assert a.players != b.players
    assert make("random", 2000).players == a.players
    assert len(set(a.players)) == 12 and set(a.players) <= set(engine.NAME_POOL)
    assert not set(a.players) & set(engine.COHORTS[12])


def test_random_names_keep_role_and_seat_layout():
    fixed, rand = make("fixed"), make("random")
    assert [fixed.roles[p] for p in fixed.players] == [rand.roles[p] for p in rand.players]
    assert sorted(rand.seats.values()) == sorted(fixed.seats.values())


def test_learner_name_changes_but_seat_stays():
    a = make("random", 2000, learning="one_mafia", condition="c2")
    b = make("random", 2001, learning="one_mafia", condition="c2")
    assert a.learners != b.learners
    assert a.seats[a.learners[0]] == b.seats[b.learners[0]] == "seat_1"


def test_random_memory_is_per_seat_and_drops_named_opinions(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "RUNS", tmp_path)
    a = make("random", 2000, learning="one_mafia", condition="c2", series="t")
    learner = a.learners[0]
    path = a.memory_dir(learner) / "current.json"
    assert path.parent.parts[-2:] == ("seat_1", "mafia")
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"version": 3, "memory": {
        "generalized_memory": "Stay quiet early.",
        "opponent_impressions": [{"agent_id": "Ada", "impression": "trusts accusers", "evidence_game_ids": ["g1"], "evidence_event_ids": [], "confidence": "low", "alternative_explanation": "none"}]}}))
    b = make("random", 2001, learning="one_mafia", condition="c2", series="t")
    memory = b.memories[b.learners[0]]
    assert b.versions[b.learners[0]] == 3
    assert memory.generalized_memory == "Stay quiet early."
    assert memory.opponent_impressions == []


def test_lean_codex_args(monkeypatch):
    from mafia_lab import codex_model
    model = object.__new__(codex_model.CodexModel)
    assert model.lean_args() == ()
    model.lean = True
    args = model.lean_args()
    assert f'model_instructions_file="{codex_model.LEAN_INSTRUCTIONS}"' in args
    assert codex_model.LEAN_INSTRUCTIONS.exists()
    assert args.count("--disable") == len(codex_model.LEAN_DISABLED)


async def test_self_audit_runs_for_c0_learner(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "RUNS", tmp_path)
    game = make("random", 2000, learning="one_mafia", condition="c0", series="t", self_audit=True,
                delay=0, max_days=1)
    await game.run()
    audits = [e for e in game.events if e["type"] == "self_audit"]
    assert [e["actor_id"] for e in audits] == game.learners
    assert audits[0]["statements"] == []


async def test_frozen_memory_from_other_series(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "RUNS", tmp_path)
    src = make("random", 2000, learning="one_mafia", condition="c2", series="train")
    path = src.memory_dir(src.learners[0]) / "current.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"version": 5, "memory": {"generalized_memory": "Lesson.", "opponent_impressions": []}}))
    game = make("random", 2001, learning="one_mafia", condition="c2", series="eval", memory_from="train",
                freeze_memory=True, delay=0, max_days=1)
    assert game.memories[game.learners[0]].generalized_memory == "Lesson."
    await game.run()
    assert not any(e["type"] == "memory_updated" for e in game.events)
    assert json.loads(path.read_text())["version"] == 5


async def test_all_player_c0_and_frozen_memory_match_setup(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "RUNS", tmp_path)
    common = dict(learning="all", personas="off", list_order="shuffled",
                  belief_checks="per_round", self_audit=True, max_days=1, delay=0)
    source = make("random", seed=4000, series="train", **common)
    await source.run()
    paired = dict(memory_from="train", freeze_memory=True, **common)
    baseline = make("random", seed=5000, series="baseline", condition="c0", **paired)
    frozen = make("random", seed=5000, series="frozen", condition="c2", **paired)
    assert (baseline.players, baseline.seats, baseline.roles) == (frozen.players, frozen.seats, frozen.roles)
    assert not baseline.personas and not frozen.personas
    assert set(baseline.versions.values()) == {0}
    assert any(frozen.versions.values())
    assert all(not memory.opponent_impressions for memory in frozen.memories.values())
    await baseline.run()
    await frozen.run()
    for game in (baseline, frozen):
        assert not any(e["type"] == "memory_updated" for e in game.events)
        assert {e["actor_id"] for e in game.events if e["type"] == "self_audit"} == set(game.players)
        probes = [e for e in game.events if e.get("request", {}).get("type") == "belief_probe_requested"]
        assert probes
        assert any(e["request"]["payload"]["targets"] != sorted(e["request"]["payload"]["targets"])
                   for e in probes)
