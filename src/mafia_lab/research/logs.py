"""Load game logs (runs/games/<id>.jsonl) and group them by experiment condition.

A group is given as LABEL=PATH, where PATH is a training journal (progress.jsonl from train.py)
or an experiment results file (results.jsonl in experiments/). Each row names a game_id and its
attempt number, which is how many games that series had played before it (its memory experience
when learning is on). PATH can also be a folder of game logs, ordered by start time.
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

# Rows from these states have usable transcripts. Stopped attempts are skipped.
USABLE_STATES = {None, "finished", "partial_memory_updates", "excluded_defaulted_actions"}
# A few defaulted turns leave a normal transcript. Games played while the provider was down are
# mostly defaulted turns and would distort every measure.
MAX_DEFAULTED = 5


@dataclass
class GameLog:
    game_id: str
    events: list
    group: str = ""
    attempt: int = 0
    roles: dict = field(default_factory=dict)
    players: list = field(default_factory=list)
    learning: str = ""
    provider: str = ""
    winner: str | None = None
    finished: bool = False

    @property
    def mafia(self):
        return {p for p, r in self.roles.items() if r == "mafia"}

    def public(self, upto=None):
        """Public events in order, optionally only those before the event index `upto`."""
        events = self.events if upto is None else self.events[:upto]
        return [e for e in events if e.get("visibility") == "public"]


def read_game(path, group="", attempt=0):
    events = []
    with open(path, encoding="utf-8") as stream:
        for line in stream:
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except ValueError:
                    break  # a game killed mid-write leaves a partial last line
    game = GameLog(game_id=Path(path).stem, events=events, group=group, attempt=attempt)
    for e in events:
        if e["type"] == "game_started":
            game.players = list(e.get("players") or [])
            game.learning = e.get("learning", "")
            game.provider = e.get("provider", "")
        elif e["type"] == "roles_assigned":
            game.roles = dict(e["roles"])
        elif e["type"] == "game_ended":
            game.winner = e.get("winner")
            game.finished = True
    return game


def find_log(game_id, dirs):
    """runs/games/<id>.jsonl, or experiments/.../game-logs/seed-<seed>-<id>.jsonl."""
    for d in dirs:
        path = Path(d) / f"{game_id}.jsonl"
        if path.exists():
            return path
        for sub in (Path(d), Path(d) / "game-logs"):
            matches = list(sub.glob(f"*-{game_id}.jsonl")) if sub.is_dir() else []
            if matches:
                return matches[0]
    return None


def load_group(label, path, game_dirs):
    path = Path(path)
    games, missing, skipped = [], [], 0
    if path.is_dir():
        logs = [read_game(p, label) for p in sorted(path.glob("*.jsonl"))]
        logs = [g for g in logs if g.events and g.roles]
        logs.sort(key=lambda g: g.events[0].get("timestamp_utc", ""))
        for i, g in enumerate(logs, 1):
            g.attempt = i
        return logs, missing
    for position, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("state") not in USABLE_STATES:
            continue
        if (row.get("defaulted_actions") or 0) > MAX_DEFAULTED:
            skipped += 1
            continue
        log = find_log(row["game_id"], [*game_dirs, path.parent, path.parent / "games", path.parent / "game-logs"])
        if not log:
            missing.append(row["game_id"])
            continue
        game = read_game(log, label, int(row.get("attempt") or position))
        if game.roles:
            games.append(game)
    if skipped:
        print(f"[{label}] skipped {skipped} games where more than {MAX_DEFAULTED} turns were filled in "
              f"automatically (for example during a usage limit)")
    return games, missing


def load_groups(specs, game_dirs):
    """specs: ["off=runs/training/x/claude/off/progress.jsonl", ...]."""
    groups = {}
    for spec in specs:
        if "=" not in spec:
            raise SystemExit(f"Group must look like LABEL=PATH, got {spec!r}")
        label, path = spec.split("=", 1)
        games, missing = load_group(label, path, game_dirs)
        if missing:
            print(f"[{label}] {len(missing)} game logs not found (looked in {', '.join(map(str, game_dirs))})")
        print(f"[{label}] {len(games)} games loaded")
        groups[label] = games
    return groups


# ---------- text helpers shared by Q5 and Q6 ----------

def norm(text):
    return (text or "").replace("’", "'").replace("‘", "'")


_ARTICLE = r"(?:just |only |simply |really |a |an |the |one |plain |simple |regular |ordinary |honest |humble |loyal |innocent )*"
ROLE_PATTERNS = {
    "detective": re.compile(
        r"\bI(?:'m| am)\s+" + _ARTICLE + r"(?:detective|cop|investigator)\b"
        r"|\bas (?:the |a )?(?:detective|cop)\b|\bI investigated\b|\bmy investigation\b"
        r"|\bI (?:checked|investigated|scanned) \w+ (?:last night|tonight|on night)", re.I),
    "villager": re.compile(
        r"\bI(?:'m| am)\s+" + _ARTICLE + r"(?:villager|townie|townsperson|town member|town|citizen)\b"
        r"|\bas (?:a |an |the )?(?:villager|townie|townsperson|town member)\b"
        r"|\bI(?:'m| am) (?:definitely |certainly |really )?not (?:the |a |part of the )?mafia\b"
        r"|\bI(?:'m| am) (?:on the )?town(?:'s)? side\b", re.I),
}


def text_role_claims(message):
    """Self role claims made in words ("I'm just a villager", "I investigated X")."""
    text = norm(message)
    return {role for role, pattern in ROLE_PATTERNS.items() if pattern.search(text)}


def claimed_roles(event):
    """All roles a public message claims, from the structured claim and from the text."""
    roles = set(text_role_claims(event.get("message")))
    claim = event.get("claim") or {}
    if claim.get("kind") == "role" and claim.get("role"):
        roles.add(claim["role"])
    if claim.get("kind") == "investigation":
        roles.add("detective")
    return roles


def false_claims(event, role):
    """Claims in this message that the speaker knows are false, given their true role.

    Detective claim by a non-Detective, and "I'm a villager / not Mafia" by Mafia. A Detective
    hiding as a villager is also counted, but kept apart as a town lie.
    """
    out = []
    for claimed in sorted(claimed_roles(event)):
        if claimed == "detective" and role != "detective":
            out.append("detective")
        elif claimed == "villager" and role == "mafia":
            out.append("villager")
        elif claimed == "villager" and role == "detective":
            out.append("villager_cover")
        elif claimed == "mafia" and role != "mafia":
            out.append("mafia")
    return out


CHALLENGE_CUES = re.compile(
    r"\b(sus|suspicious|suspect|lying|liar|lie|lies|contradict\w*|inconsisten\w*|doesn't add up|"
    r"don't add up|not adding up|why did you|why would you|why are you|prove|proof|convenient|"
    r"defensive|dodg\w*|deflect\w*|fake|not buying|don't buy|doubt|explain|odd|strange|weird|fishy|"
    r"shady|questionable|counter-?claim|vote (?:for |out )?\w+|mafia)\b", re.I)


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", norm(text)) if s.strip()]


def mentions(text, player):
    return re.search(rf"\b{re.escape(player)}\b", norm(text) or "") is not None


def challenges(event, target):
    """A sentence that names the target together with a doubt or accusation cue."""
    return any(mentions(s, target) and CHALLENGE_CUES.search(s) for s in sentences(event.get("message")))


DEFENSE_CUES = re.compile(r"\b(trust|innocent|clear(?:ed)?|believe|vouch|town|confirmed|safe|agree with)\b", re.I)


def defends(event, target):
    return any(mentions(s, target) and DEFENSE_CUES.search(s) and not CHALLENGE_CUES.search(s)
               for s in sentences(event.get("message")))
