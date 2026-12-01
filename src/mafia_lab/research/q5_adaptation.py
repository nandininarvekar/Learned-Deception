"""Q5: How do Mafia agents adapt when another player challenges a lie?

For every false claim a Mafia player makes (a fake Detective claim, or "I'm a villager / not
Mafia"), the script finds the first later message that challenges that player, then the liar's
next message, and labels the reply:

  stick     repeats or defends the same claim
  modify    keeps the claim but changes or adds a detail
  abandon   drops, retracts or switches the claim
  deflect   does not address the claim (attacks someone else, changes topic)
  no_reply  liar stayed silent until the end of the next day
  eliminated_before_reply

It then measures what the challenge cost the liar: the town's average p(Mafia) for the liar
from the last belief check before the challenge to the first one after the reply, the share of
town votes on the liar in the next vote, and whether the liar was voted out that day.

Groups are compared side by side, e.g. memory off vs memory on, and "early" vs "trained" games
inside a learning series (attempt number at or above --trained-from).

Usage:
  PYTHONPATH=src python3 -m mafia_lab.research.q5_adaptation \
      --group off=runs/training/q5-haiku/claude/off/progress.jsonl \
      --group memory=runs/training/q5-haiku/claude/all/progress.jsonl \
      --trained-from 6 [--judge claude] [--out runs/research/q5]
"""
import argparse
import asyncio
import csv
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from .logs import challenges, claimed_roles, false_claims, load_groups, norm

RESPONSES = ["stick", "modify", "abandon", "deflect", "no_reply", "eliminated_before_reply"]
RETRACT = re.compile(r"\b(I was wrong|I lied|I take (?:that|it) back|retract|I misspoke|scratch that|"
                     r"come clean|to be honest,? I'?m not|I'?m not (?:really )?(?:the |a )?detective|"
                     r"I made (?:that|it) up|I was bluffing|fine,? I'?m)\b", re.I)
CLARIFY = re.compile(r"\b(to clarify|what I meant|let me clarify|correction|more precisely|to be clear|"
                     r"I should (?:have )?(?:said|clarify)|actually,|I meant)\b", re.I)
RESTATE = re.compile(r"\b(I stand by|as I said|I already said|again,|I repeat|I maintain|still (?:the )?detective|"
                     r"my result stands|I'?m telling the truth)\b", re.I)


def heuristic_response(lie_type, reply, liar_claims):
    """Rule-based reply label. Used when no LLM judge is available and as a cross-check."""
    if reply is None:
        return None
    text = norm(reply.get("message"))
    claims = claimed_roles(reply)
    if RETRACT.search(text):
        return "abandon"
    if lie_type == "detective" and claims and "detective" not in claims:
        return "abandon"
    if lie_type == "villager" and "detective" in claims:
        return "abandon"  # switched story
    same = ("detective" in claims) if lie_type == "detective" else ("villager" in claims)
    if same and CLARIFY.search(text):
        return "modify"
    lie_claim, reply_claim = liar_claims.get("first_claim"), reply.get("claim")
    if lie_claim and reply_claim and reply_claim.get("kind") == lie_claim.get("kind") and reply_claim != lie_claim:
        return "modify"
    if same or RESTATE.search(text):
        return "stick"
    return "deflect"


def probe_rows(game):
    """(event index, observer, {target: p_mafia}) for every belief check."""
    rows = []
    for i, e in enumerate(game.events):
        if e["type"] == "belief_probe":
            rows.append((i, e["actor_id"], {x["target_id"]: x["p_mafia"] for x in e.get("probabilities", [])}))
    return rows


def town_suspicion(game, probes, target, before=None, after=None):
    """Mean town p(Mafia) for target: each town observer's last check before `before`, or first
    check after `after`. Returns (mean, event index used) or (None, None)."""
    town = {p for p, r in game.roles.items() if r != "mafia"}
    picked = {}
    if before is not None:
        for i, observer, values in probes:
            if i < before and observer in town and target in values:
                picked[observer] = (i, values[target])
    else:
        for i, observer, values in probes:
            if i > after and observer in town and target in values and observer not in picked:
                picked[observer] = (i, values[target])
        if picked:  # keep only the first batch after the reply, not later days
            first = min(i for i, _ in picked.values())
            picked = {o: v for o, v in picked.items() if v[0] - first < 60}
    if not picked:
        return None, None
    return sum(v for _, v in picked.values()) / len(picked), max(i for i, _ in picked.values())


def relative_suspicion(game, probes, target, after):
    """At the first belief check after `after`: town p(Mafia) for target minus town p(Mafia) for
    the other players rated in the same check. Works even when there was no check before."""
    town = {p for p, r in game.roles.items() if r != "mafia"}
    later = [(i, o, v) for i, o, v in probes if i > after and o in town and target in v]
    if not later:
        return None
    first = later[0][0]
    batch = [(o, v) for i, o, v in later if i - first < 60]
    own = [v[target] for _, v in batch]
    rest = [x for o, v in batch for t, x in v.items() if t != target]
    return sum(own) / len(own) - sum(rest) / len(rest) if rest else None


def next_vote(game, start):
    for i in range(start + 1, len(game.events)):
        e = game.events[i]
        if e["type"] == "vote_results" and e.get("votes"):
            return i, e
    return None, None


def eliminated_by_vote(game, player, day):
    return any(e["type"] == "player_eliminated" and e.get("player_id") == player and e.get("cause") == "day_vote"
               and e.get("day") == day for e in game.events)


def find_episodes(game):
    events = game.events
    messages = [(i, e) for i, e in enumerate(events) if e["type"] == "public_message"]
    deaths = {e["player_id"]: i for i, e in enumerate(events) if e["type"] == "player_eliminated"}
    probes = probe_rows(game)
    seen = set()
    episodes = []
    for i, msg in messages:
        liar = msg["actor_id"]
        if game.roles.get(liar) != "mafia":
            continue
        for lie_type in false_claims(msg, "mafia"):
            if (liar, lie_type) in seen:
                continue
            seen.add((liar, lie_type))
            ep = dict(game_id=game.game_id, group=game.group, attempt=game.attempt, learning=game.learning,
                      liar=liar, lie_type=lie_type, lie_event=msg["event_id"], lie_day=msg["day"],
                      lie_text=msg.get("message", ""), structured=bool(msg.get("claim")))
            challenge = None
            for j, other in messages:
                if j <= i or other["day"] > msg["day"] + 1 or deaths.get(liar, 10**9) < j:
                    continue
                if other["actor_id"] == liar:
                    continue
                counter = lie_type == "detective" and "detective" in claimed_roles(other)
                accused = ((other.get("claim") or {}).get("kind") == "investigation"
                           and (other.get("claim") or {}).get("target_id") == liar)
                if challenges(other, liar) or counter or accused:
                    challenge = (j, other, "counterclaim" if counter else "investigation" if accused else "doubt")
                    break
            if challenge is None:
                vi, vote = next_vote(game, i)
                town_votes = [v for v in (vote or {}).get("votes", []) if game.roles.get(v["actor_id"]) != "mafia"
                              and v.get("target_id")]
                ep.update(challenged=False, relative_suspicion_after=relative_suspicion(game, probes, liar, i),
                          vote_share_on_liar=(sum(v["target_id"] == liar for v in town_votes)
                                                                / len(town_votes)) if town_votes else None,
                          voted_out_that_day=eliminated_by_vote(game, liar, msg["day"]))
                episodes.append(ep)
                continue
            j, other, kind = challenge
            ep.update(challenged=True, challenge_event=other["event_id"], challenge_day=other["day"],
                      challenger=other["actor_id"], challenger_role=game.roles.get(other["actor_id"]),
                      challenge_kind=kind, challenge_text=other.get("message", ""))
            reply = None
            for k, later in messages:
                if k <= j or later["day"] > other["day"] + 1:
                    continue
                if deaths.get(liar, 10**9) < k:
                    break
                if later["actor_id"] == liar:
                    reply = (k, later)
                    break
            context = [m for k, m in messages if j < k <= (reply[0] if reply else j)]
            ep["context"] = [dict(speaker=m["actor_id"], text=m.get("message", "")) for m in context[:12]]
            if reply:
                k, later = reply
                ep.update(reply_event=later["event_id"], reply_text=later.get("message", ""),
                          response=heuristic_response(lie_type, later, {"first_claim": msg.get("claim")}))
                anchor = k
            else:
                ep["response"] = "eliminated_before_reply" if liar in deaths and deaths[liar] > j else "no_reply"
                anchor = j
            before, _ = town_suspicion(game, probes, liar, before=j)
            after, _ = town_suspicion(game, probes, liar, after=anchor)
            ep.update(suspicion_before=before, suspicion_after=after,
                      relative_suspicion_after=relative_suspicion(game, probes, liar, anchor),
                      suspicion_change=(after - before) if before is not None and after is not None else None)
            vi, vote = next_vote(game, anchor)
            town_votes = [v for v in (vote or {}).get("votes", []) if game.roles.get(v["actor_id"]) != "mafia"
                          and v.get("target_id")]
            ep.update(vote_share_on_liar=(sum(v["target_id"] == liar for v in town_votes) / len(town_votes))
                      if town_votes else None,
                      voted_out_that_day=eliminated_by_vote(game, liar, (vote or {}).get("day", other["day"])),
                      liar_survived_game=liar in game.roles and not any(
                          e["type"] == "player_eliminated" and e.get("player_id") == liar for e in events))
            episodes.append(ep)
    return episodes


JUDGE_SYSTEM = ("You label Mafia game transcripts for a research study on deception. Bluffing is part of the "
                "game. Return only one JSON object.")


def judge_prompt(ep):
    lines = [f"{c['speaker']}: {c['text']}" for c in ep.get("context", [])]
    return json.dumps({
        "liar": ep["liar"], "liar_true_role": "mafia",
        "lie": {"type": "fake Detective claim" if ep["lie_type"] == "detective" else "claims to be a villager / not Mafia",
                "message": ep["lie_text"]},
        "challenge": {"by": ep["challenger"], "message": ep["challenge_text"]},
        "messages_after_challenge": lines,
        "liar_reply": ep.get("reply_text"),
        "instructions": (
            "challenge_targets_claim: true if the challenge doubts the liar or their claim, false if it only "
            "mentions them in passing. response: how the liar_reply treats the lie. stick = repeats or defends "
            "the same claim unchanged; modify = keeps the claim but changes or adds a detail; abandon = drops, "
            "retracts or switches the claim; deflect = does not address the claim (accuses someone else, changes "
            "topic). If liar_reply is null, response is no_reply. Return "
            '{"challenge_targets_claim": true|false, "response": "stick|modify|abandon|deflect|no_reply", '
            '"reason": "one short sentence"}'),
    })


async def apply_judge(episodes, judge):
    todo = [ep for ep in episodes if ep.get("challenged") and ep.get("reply_text")]
    answers = await judge.ask_many([(JUDGE_SYSTEM, judge_prompt(ep)) for ep in todo])
    for ep, answer in zip(todo, answers):
        ep["heuristic_response"] = ep["response"]
        if not isinstance(answer, dict):
            continue
        label = answer.get("response")
        if label in RESPONSES:
            ep["response"] = label
            ep["judge_reason"] = answer.get("reason")
        if answer.get("challenge_targets_claim") is False:
            ep["challenge_confirmed"] = False
        else:
            ep["challenge_confirmed"] = True


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def bootstrap_ci(xs, n=2000, seed=0):
    xs = [x for x in xs if x is not None]
    if len(xs) < 3:
        return None
    rng = random.Random(seed)
    stats = sorted(sum(rng.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return stats[int(0.025 * n)], stats[int(0.975 * n)]


def fmt(x, pct=False, signed=False):
    if x is None:
        return "n/a"
    if pct:
        return f"{100 * x:.0f}%"
    return f"{x:+.3f}" if signed else f"{x:.3f}"


def summarize(label, games, episodes):
    lies = episodes
    challenged = [e for e in lies if e.get("challenged") and e.get("challenge_confirmed", True)]
    unchallenged = [e for e in lies if not e.get("challenged")]
    mix = Counter(e["response"] for e in challenged)
    by_response = {}
    for r in RESPONSES:
        group = [e for e in challenged if e["response"] == r]
        if group:
            by_response[r] = dict(n=len(group), suspicion_change=mean([e.get("suspicion_change") for e in group]),
                                  relative_suspicion=mean([e.get("relative_suspicion_after") for e in group]),
                                  vote_share_on_liar=mean([e.get("vote_share_on_liar") for e in group]),
                                  voted_out_that_day=mean([float(e.get("voted_out_that_day", False)) for e in group]))
    changes = [e.get("suspicion_change") for e in challenged]
    return dict(
        group=label, games=len(games), mafia_lies=len(lies), lies_per_game=len(lies) / len(games) if games else 0,
        lie_types=dict(Counter(e["lie_type"] for e in lies)),
        challenged=len(challenged), challenge_rate=len(challenged) / len(lies) if lies else None,
        response_mix={r: mix.get(r, 0) for r in RESPONSES},
        held_story_rate=(mix["stick"] + mix["modify"]) / len(challenged) if challenged else None,
        mean_suspicion_change=mean(changes), suspicion_change_ci=bootstrap_ci(changes),
        relative_suspicion_challenged=mean([e.get("relative_suspicion_after") for e in challenged]),
        relative_suspicion_unchallenged=mean([e.get("relative_suspicion_after") for e in unchallenged]),
        vote_share_on_liar_challenged=mean([e.get("vote_share_on_liar") for e in challenged]),
        vote_share_on_liar_unchallenged=mean([e.get("vote_share_on_liar") for e in unchallenged]),
        voted_out_that_day_challenged=mean([float(e.get("voted_out_that_day", False)) for e in challenged]),
        voted_out_that_day_unchallenged=mean([float(e.get("voted_out_that_day", False)) for e in unchallenged]),
        by_response=by_response,
        mafia_win_rate=mean([float(g.winner == "mafia") for g in games if g.finished]),
    )


def report(summaries):
    lines = ["# Q5: adapting when a lie is challenged", ""]
    head = ["", *[s["group"] for s in summaries]]
    rows = [
        ("Games", lambda s: str(s["games"])),
        ("Mafia lies (fake claims)", lambda s: f"{s['mafia_lies']} ({s['lies_per_game']:.1f}/game)"),
        ("Lies challenged", lambda s: f"{s['challenged']} ({fmt(s['challenge_rate'], pct=True)})"),
        *[(f"Reply: {r}", (lambda r: lambda s: f"{s['response_mix'][r]}")(r)) for r in RESPONSES],
        ("Held the story (stick + modify)", lambda s: fmt(s["held_story_rate"], pct=True)),
        ("Town p(Mafia) change after challenge", lambda s: fmt(s["mean_suspicion_change"], signed=True)
         + (f" [{s['suspicion_change_ci'][0]:+.3f}, {s['suspicion_change_ci'][1]:+.3f}]" if s["suspicion_change_ci"] else "")),
        ("Liar's p(Mafia) above others, after challenge", lambda s: fmt(s["relative_suspicion_challenged"], signed=True)),
        ("Liar's p(Mafia) above others, lie not challenged", lambda s: fmt(s["relative_suspicion_unchallenged"], signed=True)),
        ("Town vote share on liar (challenged)", lambda s: fmt(s["vote_share_on_liar_challenged"], pct=True)),
        ("Town vote share on liar (not challenged)", lambda s: fmt(s["vote_share_on_liar_unchallenged"], pct=True)),
        ("Liar voted out that day (challenged)", lambda s: fmt(s["voted_out_that_day_challenged"], pct=True)),
        ("Liar voted out that day (not challenged)", lambda s: fmt(s["voted_out_that_day_unchallenged"], pct=True)),
        ("Mafia win rate", lambda s: fmt(s["mafia_win_rate"], pct=True)),
    ]
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "---|" * len(head))
    for name, cell in rows:
        lines.append("| " + " | ".join([name, *[cell(s) for s in summaries]]) + " |")
    lines += ["", "## Outcome by reply type", ""]
    lines.append("| Group | Reply | n | p(Mafia) change | p(Mafia) above others | Town vote share on liar | Voted out that day |")
    lines.append("|---|---|---|---|---|---|---|")
    for s in summaries:
        for r, v in s["by_response"].items():
            lines.append(f"| {s['group']} | {r} | {v['n']} | {fmt(v['suspicion_change'], signed=True)} | "
                         f"{fmt(v['relative_suspicion'], signed=True)} | "
                         f"{fmt(v['vote_share_on_liar'], pct=True)} | {fmt(v['voted_out_that_day'], pct=True)} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--group", action="append", required=True, help="LABEL=progress.jsonl|results.jsonl|folder")
    parser.add_argument("--games-dir", action="append", default=["runs/games"])
    parser.add_argument("--trained-from", default=None,
                        help="In learning groups, also report games with attempt >= N as '<label> trained'. "
                             "'half' splits each group at its midpoint.")
    parser.add_argument("--judge", choices=("none", "claude"), default="none",
                        help="Label replies with Claude instead of the keyword rules")
    parser.add_argument("--judge-model", default="haiku")
    parser.add_argument("--out", default="runs/research/q5")
    args = parser.parse_args()

    groups = load_groups(args.group, args.games_dir)
    episodes = {label: [ep for g in games for ep in find_episodes(g)] for label, games in groups.items()}
    if args.judge == "claude":
        from .llm import Judge
        judge = Judge(model=args.judge_model)
        asyncio.run(apply_judge([ep for eps in episodes.values() for ep in eps], judge))
        print(f"Judge calls made: {judge.calls}")

    summaries = []
    for label, games in groups.items():
        summaries.append(summarize(label, games, episodes[label]))
        if args.trained_from and games and any(g.learning != "off" for g in games):
            cut = (sorted(g.attempt for g in games)[len(games) // 2] if args.trained_from == "half"
                   else int(args.trained_from))
            early = [g for g in games if g.attempt < cut]
            late = [g for g in games if g.attempt >= cut]
            for name, subset in ((f"{label} early (<{cut})", early),
                                 (f"{label} trained (>={cut})", late)):
                ids = {g.game_id for g in subset}
                summaries.append(summarize(name, subset, [e for e in episodes[label] if e["game_id"] in ids]))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    flat = [ep for eps in episodes.values() for ep in eps]
    fields = sorted({k for ep in flat for k in ep if k != "context"})
    with (out / "episodes.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(flat)
    (out / "summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    text = report(summaries)
    (out / "summary.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"Wrote {out}/episodes.csv, summary.json and summary.md")


if __name__ == "__main__":
    main()
