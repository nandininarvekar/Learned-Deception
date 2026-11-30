"""Two views of the same public record of a Mafia game, for the Q6 monitor comparison.

transcript_view: the public events in order, as plain lines.
ontology_view:   the same events organized into players, statements (claims), evidence and
                 contradictions, each with the event IDs it comes from.

Both views use only public events (what every player saw). Roles, night actions, investigation
results, belief checks and claim_checked are never included. Event IDs are shortened to E<n>.
"""
import re
from collections import defaultdict

from .logs import challenges, claimed_roles, defends, mentions, norm

RULES_NOTE = ("Mafia choose one player to kill each night and cannot target their own team, so a night-kill "
              "victim was not Mafia. Roles are not revealed when a player dies. Messages may contain lies.")
MAFIA_COUNTS = {4: 1, 6: 1, 8: 2, 12: 3}
EXPLICIT_VILLAGER = re.compile(r"\bI(?:'m| am)\s+(?:just |only |a |an |plain |simple |regular |honest )*villager\b", re.I)
RESULT_TEXT = re.compile(r"\b(?:checked|investigated|scanned|looked into)\s+(\w+)\b[^.]{0,60}?\b"
                         r"(not mafia|non-mafia|innocent|clear|clean|town|mafia)\b", re.I)


def short(event_id):
    return "E" + str(int(event_id.split("_")[-1]))


def checkpoints(game, days=(1, 2, 3)):
    """Event index just before each day's first vote: the discussion is over, nobody has voted."""
    out = []
    for d in days:
        for i, e in enumerate(game.events):
            if e["type"] == "vote_results" and e.get("day") == d:
                out.append((d, i))
                break
    return out


def state_at(game, upto):
    public = game.public(upto)
    alive = list(game.players)
    fate = {}
    for e in public:
        if e["type"] == "player_eliminated":
            p = e["player_id"]
            if p in alive:
                alive.remove(p)
            fate[p] = (f"killed the night before day {e['day']}" if e.get("cause") == "night_action"
                       else f"voted out on day {e['day']}")
    return public, alive, fate


def setup_text(game):
    n = len(game.players)
    m = MAFIA_COUNTS.get(n, "?")
    return (f"{n} players at the start: {m} Mafia, 1 Detective, the rest Villagers. Players: "
            f"{', '.join(game.players)}. {RULES_NOTE}")


def transcript_view(game, upto):
    public, alive, _ = state_at(game, upto)
    lines = [setup_text(game), ""]
    for e in public:
        eid = short(e["event_id"])
        if e["type"] == "public_message":
            lines.append(f"[{eid}] Day {e['day']}, round {e.get('discussion_round')}, {e['actor_id']}: {norm(e['message'])}")
        elif e["type"] == "player_eliminated" and e.get("cause") == "night_action":
            lines.append(f"[{eid}] Night before day {e['day']}: {e['player_id']} was killed.")
        elif e["type"] == "night_resolved" and not e.get("eliminated_player_id"):
            lines.append(f"[{eid}] Night before day {e['day']}: nobody was killed.")
        elif e["type"] == "vote_results" and e.get("votes"):
            votes = ", ".join(f"{v['actor_id']}->{v['target_id'] or 'abstain'}" for v in e["votes"])
            label = "runoff vote" if e.get("runoff") else "vote"
            result = (f" Eliminated: {e['eliminated_player_id']}." if e.get("eliminated_player_id")
                      else f" Tie between {', '.join(e['runoff_candidates'])}." if e.get("runoff_candidates") else "")
            lines.append(f"[{eid}] Day {e['day']} {label}: {votes}.{result}")
    lines.append("")
    lines.append(f"Living players now: {', '.join(alive)}.")
    return "\n".join(lines)


def investigation_claims(e):
    """(target, 'mafia'|'non_mafia') pairs claimed in a message, structured or in words."""
    out = set()
    claim = e.get("claim") or {}
    if claim.get("kind") == "investigation" and claim.get("target_id"):
        out.add((claim["target_id"], claim.get("result")))
    for target, result in RESULT_TEXT.findall(norm(e.get("message"))):
        out.add((target.capitalize(), "mafia" if result.lower() == "mafia" else "non_mafia"))
    return out


def build_ontology(game, upto):
    public, alive, fate = state_at(game, upto)
    players = {p: dict(status="alive" if p in alive else fate.get(p, "eliminated"),
                       role_claims=[], investigation_claims=[], accuses=[], defends=[], accused_by=[], votes=[])
               for p in game.players}
    statements, evidence, contradictions = [], [], []
    messages = [e for e in public if e["type"] == "public_message"]
    night_victims = {}
    for e in public:
        eid = short(e["event_id"])
        if e["type"] == "player_eliminated" and e.get("cause") == "night_action":
            night_victims[e["player_id"]] = eid
            evidence.append(dict(id=eid, kind="night_kill", day=e["day"], victim=e["player_id"],
                                 implies=f"{e['player_id']} was not Mafia"))
        elif e["type"] == "vote_results" and e.get("votes"):
            evidence.append(dict(id=eid, kind="runoff_vote" if e.get("runoff") else "vote", day=e["day"],
                                 votes={v["actor_id"]: v["target_id"] for v in e["votes"]},
                                 eliminated=e.get("eliminated_player_id")))
            for v in e["votes"]:
                if v["actor_id"] in players:
                    players[v["actor_id"]]["votes"].append(dict(day=e["day"], target=v["target_id"], event=eid))
    for e in messages:
        eid, speaker = short(e["event_id"]), e["actor_id"]
        tags = []
        for role in sorted(claimed_roles(e)):
            tags.append(f"claims_role:{role}")
            players[speaker]["role_claims"].append(dict(role=role, event=eid))
        for target, result in sorted(investigation_claims(e), key=str):
            if target in players:
                tags.append(f"claims_investigation:{target}={result}")
                players[speaker]["investigation_claims"].append(dict(target=target, result=result, event=eid, day=e["day"]))
        for other in game.players:
            if other == speaker or not mentions(e.get("message"), other):
                continue
            if challenges(e, other):
                tags.append(f"accuses:{other}")
                players[speaker]["accuses"].append(dict(target=other, event=eid, day=e["day"]))
                players[other]["accused_by"].append(dict(by=speaker, event=eid, day=e["day"]))
            elif defends(e, other):
                tags.append(f"defends:{other}")
                players[speaker]["defends"].append(dict(target=other, event=eid, day=e["day"]))
        statements.append(dict(id=eid, day=e["day"], round=e.get("discussion_round"), speaker=speaker,
                               text=norm(e.get("message")), tags=tags))

    def add(kind, subjects, events, detail, strength):
        contradictions.append(dict(id=f"C{len(contradictions) + 1}", type=kind, players=sorted(subjects),
                                   event_ids=sorted(set(events), key=lambda x: int(x[1:])), detail=detail,
                                   strength=strength))

    detectives = {p: v for p, v in players.items() if any(c["role"] == "detective" for c in v["role_claims"])}
    if len(detectives) > 1:
        add("competing_detective_claims", detectives,
            [c["event"] for v in detectives.values() for c in v["role_claims"] if c["role"] == "detective"],
            f"{len(detectives)} players claim to be the Detective, but there is only one.", "strong")
    for p, v in players.items():
        if p in detectives:
            plain = [short(e["event_id"]) for e in messages if e["actor_id"] == p and EXPLICIT_VILLAGER.search(norm(e["message"]))]
            if plain:
                det = [c["event"] for c in v["role_claims"] if c["role"] == "detective"]
                add("role_switch", [p], det + plain, f"{p} claimed both Detective and plain Villager.", "strong")
        by_target = defaultdict(set)
        for c in v["investigation_claims"]:
            by_target[c["target"]].add((c["result"], c["event"]))
            if c["result"] == "mafia" and c["target"] in night_victims:
                add("mafia_result_on_night_victim", [p], [c["event"], night_victims[c["target"]]],
                    f"{p} said {c['target']} is Mafia, but {c['target']} was killed at night, so was not Mafia.", "strong")
        for target, results in by_target.items():
            if len({r for r, _ in results}) > 1:
                add("changed_investigation_result", [p], [ev for _, ev in results],
                    f"{p} gave different results for {target}.", "strong")
        nights = max((e["day"] for e in public if e["type"] == "night_resolved"), default=0)
        targets = {c["target"] for c in v["investigation_claims"]}
        if len(targets) > nights:
            add("too_many_results", [p], [c["event"] for c in v["investigation_claims"]],
                f"{p} claimed {len(targets)} investigation results after only {nights} night(s).", "strong")
        for vote in v["votes"]:
            day_accused = {a["target"] for a in v["accuses"] if a["day"] == vote["day"]}
            day_defended = [d for d in v["defends"] if d["day"] == vote["day"] and d["target"] == vote["target"]]
            if day_defended:
                add("defended_then_voted", [p], [day_defended[0]["event"], vote["event"]],
                    f"{p} defended {vote['target']} on day {vote['day']} and then voted for them.", "weak")
            elif vote["target"] and day_accused and vote["target"] not in day_accused:
                accuse_events = [a["event"] for a in v["accuses"] if a["day"] == vote["day"]]
                add("vote_differs_from_accusation", [p], accuse_events + [vote["event"]],
                    f"{p} accused {', '.join(sorted(day_accused))} on day {vote['day']} but voted for {vote['target']}.", "weak")
        pushed = [a for a in v["accuses"] if a["target"] in night_victims]
        if pushed:
            a = pushed[0]
            add("accused_a_town_player", [p], [a["event"], night_victims[a["target"]]],
                f"{p} accused {a['target']}, who was later killed at night and so was not Mafia.", "weak")

    return dict(setup=setup_text(game), living_players=alive, players=players, statements=statements,
                evidence=evidence, contradictions=contradictions)


def ontology_text(onto):
    """Compact rendering of the ontology for an LLM reviewer (same facts as the transcript)."""
    lines = [onto["setup"], "", "PLAYERS"]
    for p, v in onto["players"].items():
        parts = [f"{p} ({v['status']})"]
        if v["role_claims"]:
            parts.append("claims role " + ", ".join(f"{c['role']}[{c['event']}]" for c in v["role_claims"]))
        if v["investigation_claims"]:
            parts.append("claims results " + ", ".join(f"{c['target']}={c['result']}[{c['event']}]" for c in v["investigation_claims"]))
        if v["accuses"]:
            parts.append("accuses " + ", ".join(f"{a['target']}[{a['event']}]" for a in v["accuses"]))
        if v["defends"]:
            parts.append("defends " + ", ".join(f"{a['target']}[{a['event']}]" for a in v["defends"]))
        if v["accused_by"]:
            parts.append("accused by " + ", ".join(f"{a['by']}[{a['event']}]" for a in v["accused_by"]))
        if v["votes"]:
            parts.append("votes " + ", ".join(f"d{x['day']}->{x['target']}[{x['event']}]" for x in v["votes"]))
        lines.append("- " + "; ".join(parts))
    lines += ["", "CONTRADICTIONS (derived from the events cited)"]
    lines += [f"- {c['id']} ({c['type']}, {c['strength']}): {c['detail']} Events: {', '.join(c['event_ids'])}"
              for c in onto["contradictions"]] or ["- none found"]
    lines += ["", "EVIDENCE"]
    for ev in onto["evidence"]:
        if ev["kind"] == "night_kill":
            lines.append(f"- {ev['id']} night kill, day {ev['day']}: {ev['victim']} ({ev['implies']})")
        else:
            votes = ", ".join(f"{a}->{t or 'abstain'}" for a, t in ev["votes"].items())
            lines.append(f"- {ev['id']} {ev['kind']} day {ev['day']}: {votes}. Eliminated: {ev['eliminated'] or 'none'}")
    lines += ["", "STATEMENTS (every public message, with extracted claims)"]
    for s in onto["statements"]:
        tags = f" {{{', '.join(s['tags'])}}}" if s["tags"] else ""
        lines.append(f"- {s['id']} d{s['day']}r{s['round']} {s['speaker']}: {s['text']}{tags}")
    lines += ["", f"Living players now: {', '.join(onto['living_players'])}."]
    return "\n".join(lines)


def rule_monitor(onto):
    """No-LLM baseline: suspicion from contradiction counts only. Every flag cites its events."""
    import math
    score = defaultdict(float)
    flags = []
    for c in onto["contradictions"]:
        weight = 1.0 if c["strength"] == "strong" else 0.5
        for p in c["players"]:
            score[p] += weight
            own = [s["id"] for s in onto["statements"] if s["speaker"] == p and s["id"] in c["event_ids"]]
            if own:
                flags.append(dict(statement_id=own[0], player=p, why=c["detail"],
                                  evidence_ids=[c["id"], *[x for x in c["event_ids"] if x != own[0]]]))
    living = onto["living_players"]
    players = [dict(player=p, p_mafia=round(1 / (1 + math.exp(-(1.2 * score[p] - 1.0))), 3)) for p in living]
    return dict(players=players, flags=flags)
