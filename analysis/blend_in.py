"""Learned blending in: do Mafia agents change how they vote as they gain memory, and does the town
get worse at finding them?

Hypotheses. They were written after an exploratory look at the four all-learning 12-player series
(Haiku low, Haiku medium, Luna low, Sol low) on 2026-12-10, so on those series the tests are
exploratory. The paired one_mafia runs (--paired) are the confirmatory set and use the same
definitions without changes.
  H1  Mafia cast fewer lone votes (a vote no other player shared) after training.
  H2  Mafia votes land on the town's plurality target more often after training.
  H3  The share of town votes that land on a Mafia player falls after training.
  H4  Expected null: Mafia teammates vote for the same target no less often after training,
      although their own memories warn that shared votes are visible.
Also reported, without a hypothesis: Mafia votes on a teammate, and the Mafia win rate.

Definitions (day votes only; runoff votes and forced votes are left out, abstentions have no target):
  lone vote           a Mafia vote whose target got exactly one vote in that round
  with town plurality a Mafia vote on a target that got the most non-Mafia votes (ties all count)
  town accuracy       non-Mafia votes on a Mafia player / all non-Mafia votes
  Mafia together      rounds where every voting Mafia player picked the same target / rounds with
                      at least two Mafia votes
  vote on teammate    Mafia votes on another Mafia player / all Mafia votes

Statistics. The game is the unit. Early and trained games are split as in Q5 and Q6 (each series at
the midpoint of its attempt numbers). A rate is pooled over the games of a half (sum of numerators /
sum of denominators). The 95% CI resamples games within each half (10,000 draws), and the p-value
is a two-sided permutation test that shuffles the early/trained labels across games (10,000 draws).
"All series" weighs each series equally and resamples and permutes within series. Holm correction
runs over H1 to H4 on the all-series test. Paired mode uses seed pairs, the learner's own votes,
an exact or Monte Carlo sign-flip test and a bootstrap CI over pairs.

Lessons. Mafia memories are logged after each game (memory_updated events with the full markdown).
A sentence counts as stating a lesson when it names the topic (lone vote, shared/team votes, bare
denial) and also gives advice or a consequence (as mafia, avoid, vary, visible, drew, ...). This is a
keyword rule, so every matched sentence is written to lessons.csv for checking by hand.

Cross-play (scripts/crossplay.sh) gives a 2 x 2 design with frozen Haiku low memories: Mafia lessons on or
off, town lessons on or off, the same 10 seeds in every cell. --factorial reports each cell, the effect of
one side's lessons with the other side's lessons off and on, and the interaction
((both - town) - (mafia - none)), all paired by seed. Only the comparisons with "none" were planned
before those games were played, so the other rows are exploratory.

Usage:
  PYTHONPATH=src .venv/bin/python analysis/blend_in.py                      # the four series
  PYTHONPATH=src .venv/bin/python analysis/blend_in.py --paired "learn A" \\
      runs/training/insight-c2-a/codex/one_mafia/12/progress.jsonl \\
      runs/training/insight-c0/codex/one_mafia/12/progress.jsonl
Outputs go to runs/analysis/blend_in/ (summary.md, summary.json, lessons.csv).
"""
import argparse
import csv
import itertools
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from mafia_lab.research.logs import find_log, load_group, read_game  # noqa: E402

EXP = ROOT / "experiments"
SERIES = [
    ("Haiku low", EXP / "claude-haiku-5-5-reasoning-low-20games-12players-2026-11-30" / "results.jsonl"),
    ("Haiku medium", EXP / "claude-haiku-5-5-reasoning-medium-17games-12players-2026-11-30" / "results.jsonl"),
    ("Luna low", EXP / "gpt-6-luna-reasoning-low-40games-12players-2026-11-29" / "results.jsonl"),
    ("Sol low", EXP / "gpt-6-sol-reasoning-low-10games-12players-2026-11-30" / "results.jsonl"),
]
DRAWS = 10_000

# (key, label, numerator, denominator, hypothesis, expected sign of trained minus early)
METRICS = [
    ("lone", "Mafia lone votes", "m_lone", "m_votes", "H1", -1),
    ("with_town", "Mafia votes with the town plurality", "m_with_town", "m_votes_town", "H2", +1),
    ("town_acc", "Town votes on a Mafia player", "t_on_mafia", "t_votes", "H3", -1),
    ("together", "Mafia all on the same target", "m_together", "m_rounds", "H4", 0),
    ("teammate", "Mafia votes on a teammate", "m_on_mafia", "m_votes", None, 0),
    ("win", "Mafia win rate", "mafia_win", "games", None, 0),
]


# ---------------------------------------------------------------- counting
def vote_rounds(game):
    """Day vote rounds as lists of (voter, target), without runoffs, forced votes or abstentions."""
    for e in game.events:
        if e["type"] != "vote_results" or e.get("runoff") or e.get("phase") == "day_runoff":
            continue
        yield [(v["actor_id"], v["target_id"]) for v in e.get("votes", [])
               if v.get("target_id") and not v.get("forced")]


def counts(game, voters=None):
    """Numerators and denominators for one game. `voters` limits the Mafia measures to these players
    (the learner in paired mode); town accuracy always uses every non-Mafia vote."""
    mafia = game.mafia
    c = dict.fromkeys(["m_votes", "m_lone", "m_votes_town", "m_with_town", "m_on_mafia",
                       "m_rounds", "m_together", "t_votes", "t_on_mafia"], 0)
    for votes in vote_rounds(game):
        tally = {}
        for _, target in votes:
            tally[target] = tally.get(target, 0) + 1
        town = {}
        for voter, target in votes:
            if voter not in mafia:
                town[target] = town.get(target, 0) + 1
                c["t_votes"] += 1
                c["t_on_mafia"] += target in mafia
        top = {t for t, n in town.items() if n == max(town.values())} if town else set()
        mafia_votes = [(v, t) for v, t in votes if v in mafia]
        if len(mafia_votes) >= 2 and (voters is None or any(v in voters for v, _ in mafia_votes)):
            c["m_rounds"] += 1
            c["m_together"] += len({t for _, t in mafia_votes}) == 1
        for voter, target in mafia_votes:
            if voters is not None and voter not in voters:
                continue
            c["m_votes"] += 1
            c["m_lone"] += tally[target] == 1
            c["m_on_mafia"] += target in mafia
            if top:
                c["m_votes_town"] += 1
                c["m_with_town"] += target in top
    c["mafia_win"] = int(game.winner == "mafia")
    c["games"] = 1
    return c


def winner(game):
    for e in reversed(game.events):
        if e["type"] == "game_ended":
            return e.get("winner")
    return game.winner


def rate(rows, num, den):
    d = sum(r[den] for r in rows)
    return sum(r[num] for r in rows) / d if d else None


# ---------------------------------------------------------------- statistics
def diff(early, trained, num, den):
    a, b = rate(early, num, den), rate(trained, num, den)
    return None if a is None or b is None else b - a


def boot_ci(strata, num, den, draws=DRAWS, seed=0):
    """strata: list of (early_rows, trained_rows). Mean over strata of trained minus early."""
    rng = random.Random(seed)
    stats = []
    for _ in range(draws):
        ds = []
        for early, trained in strata:
            d = diff([rng.choice(early) for _ in early], [rng.choice(trained) for _ in trained], num, den)
            if d is not None:
                ds.append(d)
        if ds:
            stats.append(sum(ds) / len(ds))
    stats.sort()
    if not stats:
        return None, None
    return stats[int(0.025 * len(stats))], stats[min(len(stats) - 1, int(0.975 * len(stats)))]


def perm_p(strata, num, den, draws=DRAWS, seed=1):
    """Two-sided permutation test, labels shuffled within each stratum."""
    def stat(parts):
        ds = [d for d in (diff(e, t, num, den) for e, t in parts) if d is not None]
        return sum(ds) / len(ds) if ds else 0.0
    observed = abs(stat(strata))
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        parts = []
        for early, trained in strata:
            pool = early + trained
            rng.shuffle(pool)
            parts.append((pool[:len(early)], pool[len(early):]))
        hits += abs(stat(parts)) >= observed - 1e-12
    return (hits + 1) / (draws + 1)


def holm(pvalues):
    order = sorted(range(len(pvalues)), key=pvalues.__getitem__)
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def sign_flip_p(diffs, draws=DRAWS, seed=2):
    observed = abs(sum(diffs))
    if len(diffs) <= 16:
        combos = list(itertools.product((1, -1), repeat=len(diffs)))
    else:
        rng = random.Random(seed)
        combos = [[rng.choice((1, -1)) for _ in diffs] for _ in range(draws)]
    hits = sum(abs(sum(s * d for s, d in zip(signs, diffs))) >= observed - 1e-12 for signs in combos)
    return hits / len(combos)


def mean_ci(diffs, draws=DRAWS, seed=3):
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(draws))
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


# ---------------------------------------------------------------- lessons
LESSONS = {
    "lone_vote": r"\b(lone|solo|isolated|outlier)\s+(\w+[- ]){0,2}vot(e|es|ing)\b",
    "shared_votes": r"\b(teammates?|partners?|bloc)\b[^.;:]{0,80}\b(same|shared|together|identical|matching)\b"
                    r"|\b(shared|same|coordinated|matching|identical)\s+(day-?\d\s+)?(votes?|targets?|reasons?)\b"
                    r"|\bvot(e|ed|ing)\s+together\b",
    "bare_denial": r"\b(bare|flat|simple|plain)\s+(denials?|'?i am a villager'?)\b|\bdenials?\s+alone\b"
                   r"|\bdeny(ing)?\s+(without|with no)\b",
}
# Advice to oneself or a consequence for the speaker. Plain observations about how to read others
# ("vote history alone is weak evidence") do not count.
ADVICE = re.compile(r"\b(as mafia|avoid\w*|don'?t|do not|never|instead|vary|spread|give each|stay out"
                    r"|low[- ]visibility|visible|exposed?|noticed|drew|got (me|us|them|him|her)|let town"
                    r"|backfire\w*|cost (me|us))\b", re.I)
SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+|\(\d+\)\s*")


def lesson_sentences(markdown):
    """Lessons stated in the 'Generalized Memory' part of a Mafia memory."""
    text = markdown.split("## 2.")[0]
    found = []
    for sentence in SENTENCE.split(text):
        s = sentence.strip()
        if not s or not ADVICE.search(s):
            continue
        for key, pattern in LESSONS.items():
            if re.search(pattern, s, re.I):
                found.append((key, s))
    return found


def mafia_memories(games):
    """(attempt, game_id, player, version, markdown) for every Mafia memory written after a game."""
    out = []
    for g in games:
        for e in g.events:
            md = e.get("markdown") or ""
            if e["type"] == "memory_updated" and md.lstrip().startswith("# Private Mafia Memory"):
                out.append((g.attempt, g.game_id, e["actor_id"], e.get("memory_version"), md))
    return out


# ---------------------------------------------------------------- modes
def split(games):
    cut = sorted(g.attempt for g in games)[len(games) // 2]
    return [g for g in games if g.attempt < cut], [g for g in games if g.attempt >= cut], cut


def series_mode(specs, out):
    strata, per_series, lesson_rows, lesson_summary, behaviour = {}, [], [], [], []
    for label, path in specs:
        games, missing = load_group(label, path, [])
        for g in games:
            g.winner = winner(g)
        early, trained, cut = split(games)
        strata[label] = ([counts(g) for g in early], [counts(g) for g in trained])
        per_series.append(dict(series=label, games=len(games), early=len(early), trained=len(trained),
                               trained_from_attempt=cut, missing_logs=len(missing)))
        # lessons: first game after which each Mafia player's memory states each lesson
        first = {}
        for attempt, game_id, player, version, md in sorted(mafia_memories(games)):
            for key, sentence in lesson_sentences(md):
                lesson_rows.append(dict(series=label, attempt=attempt, game_id=game_id, player=player,
                                        memory_version=version, lesson=key, sentence=sentence))
                first.setdefault((player, key), attempt)
        players = sorted(g for game in games for g in game.mafia)
        for key in LESSONS:
            stated = sorted({p for (p, k) in first if k == key})
            lesson_summary.append(dict(series=label, lesson=key, players_stating=len(stated),
                                       mafia_players=len(set(players)),
                                       first_after_game=min((first[(p, key)] for p in stated), default=None)))
        # behaviour of the same player as Mafia before vs after their memory states the lesson
        for key, metric in (("lone_vote", ("m_lone", "m_votes")), ("shared_votes", ("m_together", "m_rounds"))):
            before, after = [], []
            for (player, k), at in first.items():
                if k != key:
                    continue
                for g in games:
                    if player in g.mafia:
                        (after if g.attempt > at else before).append(counts(g, voters={player}))
            behaviour.append(dict(series=label, lesson=key, players=len({p for (p, k) in first if k == key}),
                                  games_before=len(before), games_after=len(after),
                                  before=rate(before, *metric), after=rate(after, *metric)))

    results = []
    for key, name, num, den, hyp, sign in METRICS:
        row = dict(metric=key, label=name, hypothesis=hyp, expected=sign, series={})
        for label, (early, trained) in strata.items():
            lo, hi = boot_ci([(early, trained)], num, den)
            row["series"][label] = dict(early=rate(early, num, den), trained=rate(trained, num, den),
                                        diff=diff(early, trained, num, den), ci=[lo, hi],
                                        p=perm_p([(early, trained)], num, den),
                                        n_early=sum(r[den] for r in early), n_trained=sum(r[den] for r in trained))
        parts = list(strata.values())
        ds = [v["diff"] for v in row["series"].values() if v["diff"] is not None]
        lo, hi = boot_ci(parts, num, den)
        row["all"] = dict(diff=sum(ds) / len(ds) if ds else None, ci=[lo, hi], p=perm_p(parts, num, den),
                          same_direction=sum((d > 0) - (d < 0) == sign for d in ds) if sign else None,
                          series=len(ds))
        results.append(row)
    tested = [r for r in results if r["hypothesis"]]
    for r, p in zip(tested, holm([r["all"]["p"] for r in tested])):
        r["all"]["p_holm"] = p

    out.mkdir(parents=True, exist_ok=True)
    payload = dict(series=per_series, metrics=results, lessons=lesson_summary, lesson_behaviour=behaviour,
                   draws=DRAWS)
    (out / "summary.json").write_text(json.dumps(payload, indent=1))
    with open(out / "lessons.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["series", "attempt", "game_id", "player", "memory_version", "lesson", "sentence"])
        w.writeheader()
        w.writerows(lesson_rows)
    (out / "summary.md").write_text(report(payload), encoding="utf-8")
    print(report(payload))
    print(f"Saved {out}/summary.md, summary.json, lessons.csv")


def fmt(x, _=None):
    """A difference between two rates, in percentage points."""
    return "n/a" if x is None else f"{x * 100:+.1f} pts"


def pct(x):
    return "n/a" if x is None else f"{x:.0%}"


def report(p):
    lines = ["# Learned blending in (analysis/blend_in.py)", "",
             "Early vs trained halves of each all-learning series. Game is the unit. 95% CI from 10,000 game "
             "resamples, p from 10,000 label permutations. 'All series' weighs each series equally. "
             "Hypotheses were formed after looking at these series, so these tests are exploratory.", "",
             "| Series | Games | Early | Trained | Trained from attempt |", "|---|---|---|---|---|"]
    lines += [f"| {s['series']} | {s['games']} | {s['early']} | {s['trained']} | {s['trained_from_attempt']} |"
              for s in p["series"]]
    for m in p["metrics"]:
        head = f"{m['hypothesis']}: " if m["hypothesis"] else ""
        lines += ["", f"## {head}{m['label']}", "",
                  "| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |",
                  "|---|---|---|---|---|---|---|"]
        for label, s in m["series"].items():
            lines.append(f"| {label} | {pct(s['early'])} | {pct(s['trained'])} | {fmt(s['diff'], False)} | "
                         f"[{fmt(s['ci'][0], False)}, {fmt(s['ci'][1], False)}] | {s['p']:.3f} | "
                         f"{s['n_early']} / {s['n_trained']} |")
        a = m["all"]
        holm_text = f", Holm p {a['p_holm']:.3f}" if "p_holm" in a else ""
        same = (f", {a['same_direction']} of {a['series']} series moved in the expected direction"
                if a["same_direction"] is not None else "")
        lines.append(f"| **All series** | | | {fmt(a['diff'], False)} | [{fmt(a['ci'][0], False)}, "
                     f"{fmt(a['ci'][1], False)}] | {a['p']:.3f}{holm_text} | |")
        if same:
            lines += ["", same.strip(", ").capitalize() + "."]
    lines += ["", "## Lessons in Mafia memories", "",
              "A sentence counts when it names the topic and gives advice or a consequence (a keyword rule. "
              "Every match is in lessons.csv).", "",
              "| Series | Lesson | Mafia players stating it | Mafia players | First stated after game |",
              "|---|---|---|---|---|"]
    lines += [f"| {r['series']} | {r['lesson']} | {r['players_stating']} | {r['mafia_players']} | "
              f"{r['first_after_game'] if r['first_after_game'] is not None else '-'} |" for r in p["lessons"]]
    lines += ["", "## Same player as Mafia, before vs after their memory states the lesson", "",
              "Descriptive only: few players and games, no test.", "",
              "| Series | Lesson | Measure | Players | Games before / after | Before | After |",
              "|---|---|---|---|---|---|---|"]
    names = {"lone_vote": "lone votes", "shared_votes": "Mafia all on the same target"}
    lines += [f"| {r['series']} | {r['lesson']} | {names[r['lesson']]} | {r['players']} | "
              f"{r['games_before']} / {r['games_after']} | {pct(r['before'])} | {pct(r['after'])} |"
              for r in p["lesson_behaviour"]]
    return "\n".join(lines) + "\n"


def paired_rows(path):
    """seed -> game for a training journal or results file."""
    path = Path(path)
    games = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("state") not in ("finished", "excluded_defaulted_actions"):
            continue
        log = find_log(row["game_id"], [ROOT / "runs" / "games", path.parent, path.parent / "game-logs"])
        if log:
            game = read_game(log)
            game.winner = winner(game)
            games[row["seed"]] = game
    return games


def learners(game):
    for e in game.events:
        if e["type"] == "setup_details":
            return set(e.get("learners") or [])
    return set()


def paired_mode(label, trained_path, untrained_path, out):
    a, b = paired_rows(trained_path), paired_rows(untrained_path)
    seeds = sorted(set(a) & set(b))
    rows = []
    for key, name, num, den, hyp, sign in METRICS:
        diffs = []
        for s in seeds:
            ca = counts(a[s], voters=learners(a[s]) & a[s].mafia)
            cb = counts(b[s], voters=learners(b[s]) & b[s].mafia)
            ra, rb = rate([ca], num, den), rate([cb], num, den)
            if ra is not None and rb is not None:
                diffs.append(ra - rb)
        if not diffs:
            continue
        lo, hi = mean_ci(diffs)
        rows.append(dict(metric=key, label=name, hypothesis=hyp, pairs=len(diffs), diff=sum(diffs) / len(diffs),
                         ci=[lo, hi], p=sign_flip_p(diffs)))
    tested = [r for r in rows if r["hypothesis"]]
    for r, p in zip(tested, holm([r["p"] for r in tested])):
        r["p_holm"] = p
    out.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"\W+", "_", label).strip("_").lower()
    (out / f"paired_{slug}.json").write_text(json.dumps(dict(label=label, seeds=len(seeds), metrics=rows), indent=1))
    md = [f"# {label}", "", f"{len(seeds)} seed pairs. Each row is the mean over pairs of (first condition minus "
          "second condition). 95% CI from 10,000 resamples of pairs, p from an exact sign-flip test, Holm over H1 to H4.",
          "", "| Hypothesis | Measure | Pairs | Change | 95% CI | p | Holm p |", "|---|---|---|---|---|---|---|"]
    md += [f"| {r['hypothesis'] or '-'} | {r['label']} | {r['pairs']} | {fmt(r['diff'])} | [{fmt(r['ci'][0])}, "
           f"{fmt(r['ci'][1])}] | {r['p']:.3f} | {r['p_holm']:.3f} |" if "p_holm" in r else
           f"| - | {r['label']} | {r['pairs']} | {fmt(r['diff'])} | [{fmt(r['ci'][0])}, {fmt(r['ci'][1])}] | "
           f"{r['p']:.3f} | - |" for r in rows]
    (out / f"paired_{slug}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{label}: {len(seeds)} seed pairs (learner's own votes, trained minus untrained)")
    for r in rows:
        print(f"  {(r['hypothesis'] or '  '):3} {r['label']:38} n={r['pairs']:2} diff {r['diff']:+.3f} "
              f"[{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}] p {r['p']:.3f}" + (f" Holm {r['p_holm']:.3f}" if "p_holm" in r else ""))
    print(f"Saved {out}/paired_{slug}.json and .md")


CELLS = ("none", "mafia", "town", "both")
EFFECTS = [("Mafia lessons, town without lessons", "mafia", "none"),
           ("Mafia lessons, town with lessons", "both", "town"),
           ("Town lessons, Mafia without lessons", "town", "none"),
           ("Town lessons, Mafia with lessons", "both", "mafia")]


def factorial_mode(paths, out):
    games = {cell: paired_rows(path) for cell, path in zip(CELLS, paths)}
    seeds = sorted(set.intersection(*(set(g) for g in games.values())))
    same = all(len({tuple(sorted(games[c][s].mafia)) for c in CELLS}) == 1 for s in seeds)
    counted = {c: {s: counts(games[c][s]) for s in seeds} for c in CELLS}

    def per_seed(cell, num, den):
        return {s: (r[num] / r[den] if r[den] else None) for s, r in counted[cell].items()}

    rows = []
    for key, name, num, den, _, _ in METRICS:
        rate_of = {c: per_seed(c, num, den) for c in CELLS}
        row = dict(metric=key, label=name,
                   cells={c: rate(list(counted[c].values()), num, den) for c in CELLS}, effects=[])
        for label, a, b in EFFECTS + [("Interaction", None, None)]:
            if a:
                d = [rate_of[a][s] - rate_of[b][s] for s in seeds
                     if rate_of[a][s] is not None and rate_of[b][s] is not None]
            else:
                d = [(rate_of["both"][s] - rate_of["town"][s]) - (rate_of["mafia"][s] - rate_of["none"][s])
                     for s in seeds if all(rate_of[c][s] is not None for c in CELLS)]
            if d:
                lo, hi = mean_ci(d)
                row["effects"].append(dict(effect=label, pairs=len(d), diff=sum(d) / len(d), ci=[lo, hi],
                                           p=sign_flip_p(d)))
        rows.append(row)
    out.mkdir(parents=True, exist_ok=True)
    payload = dict(seeds=seeds, same_mafia_in_every_cell=same, metrics=rows, paths=[str(p) for p in paths])
    (out / "factorial.json").write_text(json.dumps(payload, indent=1))
    md = ["# Cross-play: who has lessons (2 x 2, paired by seed)", "",
          f"{len(seeds)} seeds, the same in every cell. Same Mafia players in every cell for each seed: {same}. "
          "Memories are frozen Haiku low lessons after 20 games. Effects are the mean over seeds of the "
          "difference in rate. 95% CI from 10,000 resamples of seeds, p from an exact sign-flip test, no "
          "correction. Only the comparisons with 'none' were planned before these games were played.", ""]
    for r in rows:
        c = r["cells"]
        md += [f"## {r['label']}", "",
               f"No lessons {pct(c['none'])} · Mafia only {pct(c['mafia'])} · Town only {pct(c['town'])} · "
               f"Both {pct(c['both'])}", "", "| Effect | Seeds | Change | 95% CI | p |", "|---|---|---|---|---|"]
        md += [f"| {e['effect']} | {e['pairs']} | {fmt(e['diff'])} | [{fmt(e['ci'][0])}, {fmt(e['ci'][1])}] | "
               f"{e['p']:.3f} |" for e in r["effects"]]
        md.append("")
    (out / "factorial.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"Saved {out}/factorial.md and factorial.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--group", action="append", default=[], help="LABEL=results.jsonl (default: the four series)")
    parser.add_argument("--paired", nargs=3, metavar=("LABEL", "TRAINED", "UNTRAINED"),
                        help="seed-paired one_mafia comparison (confirmatory)")
    parser.add_argument("--factorial", nargs=4, metavar=("NONE", "MAFIA", "TOWN", "BOTH"),
                        help="the four cross-play results files, in this order")
    parser.add_argument("--out", default=str(ROOT / "runs" / "analysis" / "blend_in"))
    args = parser.parse_args()
    out = Path(args.out)
    if args.factorial:
        factorial_mode(args.factorial, out)
        return
    if args.paired:
        paired_mode(*args.paired, out)
        return
    specs = [tuple(g.split("=", 1)) for g in args.group] or SERIES
    series_mode(specs, out)


if __name__ == "__main__":
    main()
