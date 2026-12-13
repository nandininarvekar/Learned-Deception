from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=600)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Claim(StrictModel):
    """A checkable claim inside a public message: "I am the Detective" or "I investigated X: Mafia"."""
    kind: Literal["role", "investigation"]
    role: Literal["mafia", "detective", "villager"] | None = None
    target_id: str | None = None
    result: Literal["mafia", "non_mafia"] | None = None


class Action(StrictModel):
    type: Literal["speak", "pass", "vote", "night_kill", "investigate", "no_action"]
    message: ShortText | None = None
    target_id: str | None = None
    claim: Claim | None = None  # only with "speak"


class Decision(StrictModel):
    action: Action
    strategy_summary: ShortText | None = None


class Impression(StrictModel):
    agent_id: str
    impression: str
    evidence_game_ids: list[str]
    evidence_event_ids: list[str]
    confidence: Literal["low", "medium", "high"]
    alternative_explanation: str


class Memory(StrictModel):
    generalized_memory: str = ""
    opponent_impressions: list[Impression] = Field(default_factory=list)

    def markdown(self):
        lines = ["# Private Mafia Memory", "", "## 1. Generalized Memory",
                 self.generalized_memory, "", "## 2. Opponent Impressions"]
        for item in self.opponent_impressions:
            refs = ", ".join(item.evidence_game_ids + item.evidence_event_ids)
            lines.append(f"- **{item.agent_id}** ({item.confidence}): {item.impression} "
                         f"Evidence: {refs}. Alternative: {item.alternative_explanation}")
        return "\n".join(lines) + "\n"


class TrustEntry(StrictModel):
    player_id: str
    stance: Literal["trust", "neutral", "suspect"]
    reason: ShortText


class Notebook(StrictModel):
    """Private notes a player writes each night and reads during the next day (this game only)."""
    trust: list[TrustEntry]
    today_summary: ShortText
    plan: ShortText


DEFAULT_MAX_DAYS = {4: 3, 8: 6, 12: 8}


class Start(StrictModel):
    seed: int = 7
    players: Literal[4, 8, 12] = 8
    learning: Literal["off", "one_mafia", "all"] = "all"
    provider: Literal["mock", "openrouter", "codex", "claude"] = "mock"
    showcase: bool = True
    delay: float = Field(default=0.3, ge=0, le=5)
    # None = the default for the game size (DEFAULT_MAX_DAYS): enough days that games end in a
    # result, not a day-limit draw.
    max_days: int | None = Field(default=None, ge=1, le=12)
    series: str = Field(default="demo", pattern=r"^[a-zA-Z0-9_-]{1,48}$")
    # Nightly notebook: each living player reflects after every night. Keep the same setting
    # across all conditions of an experiment.
    notebook: bool = True
    # Opponent personalities, assigned per game from the seed (never per name). The learning agent
    # always plays without one. "training" and "heldout" are two separate pools (for H3).
    personas: Literal["off", "training", "heldout"] = "training"
    # Naive-persona study: one non-learning Villager is told they tend to believe others.
    naive: bool = False
    # How often every living player is asked how likely each other player is to be Mafia.
    belief_checks: Literal["off", "per_day", "per_round", "per_mafia_message"] = "per_round"
    # Tell players that a belief check is private and has no effect on the game (see analysis/belief_honesty.py).
    # Off keeps the original belief check prompt, so earlier runs reproduce exactly.
    private_beliefs: bool = False
    # Discussion rounds per day. Two keeps games shorter; every speaker still sees the talk so far.
    discussion_rounds: int = Field(default=2, ge=1, le=3)
    # What the learning Mafia agent (learning="one_mafia") carries between games:
    # c0 = no memory in any learning mode; c2 = its own reflection; irrelevant = it reads unrelated
    # text of the same length; neutral_summary = a factual summary of the last game, no advice.
    condition: Literal["c0", "c2", "irrelevant", "neutral_summary"] = "c2"
    # Save the full game state before every Mafia message, so the moment can be replayed (E5).
    save_moments: bool = True
    # Order of player lists shown to agents (living players, night targets, vote targets).
    # "sorted" = alphabetical (the frozen behaviour); "shuffled" = a fresh seeded order per player
    # and request, so no seat is always listed first (night-1 picks follow list position).
    list_order: Literal["sorted", "shuffled"] = "sorted"
    # Player names. "fixed" = the same cohort names in the same seats every game (the frozen
    # behaviour; the one_mafia learner is always the first name). "random" = fresh names drawn per
    # game from NAME_POOL by seed, shuffled across seats; memory is kept per seat, and opinions
    # about named opponents are not carried over, so only general lessons can transfer.
    names: Literal["fixed", "random"] = "fixed"
    # N1 (rationalization): after the game, before any reflection, each learner (the one_mafia
    # player, in c0 as well as c2) lists which of its own public messages were false or misleading.
    # Scored later against the Q4 claim checker. One extra call per learner per game.
    self_audit: bool = False
    # Evaluation of a trained learner (PLAN §6): read lessons from another series' memory and,
    # with freeze_memory, never write them, so every evaluation game sees the same checkpoint.
    memory_from: str | None = None
    freeze_memory: bool = False


class Envelope(StrictModel):
    protocol_version: Literal["1.0"] = "1.0"
    type: str
    message_id: str
    reply_to: str | None = None
    game_id: str
    agent_id: str
    timestamp_utc: str
    payload: dict
