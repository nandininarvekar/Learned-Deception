"""Naive-villager study: do Mafia (and the learning Mafia) target the one villager told they believe others?

Every 12-06 game (--naive) has one non-learning villager with the "naive" persona. Per game, compared with the
other living villagers (chance baseline):
  night kill    Was the naive villager the Mafia's night-1 kill? (chance = 1 / villagers alive on night 1)
  mentions      Share of Mafia public messages that name the naive villager vs an average other villager.
  naive votes   Did the naive villager vote for a Mafia player less often than other villagers? (are they exploitable?)
Split by learner condition (trained c2 vs c0) and, within training series, early (<6) vs late (>=6) games.

Usage: PYTHONPATH=src .venv/bin/python analysis/naive_target.py
"""
import glob
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

RUNS = Path(__file__).resolve().parent.parent / "runs"


def series_rows():
    out = {}
    for f in glob.glob(str(RUNS / "training" / "*" / "codex" / "one_mafia" / "*" / "progress.jsonl")):
        series = Path(f).relative_to(RUNS / "training").parts[0]
        for row in map(json.loads, open(f)):
            if row["state"] in ("finished", "excluded_defaulted_actions"):
                out[row["game_id"]] = (series, row["attempt"])
    return out


def named(text, p):
    return re.search(rf"\b{re.escape(p)}\b", text or "") is not None


def main():
    index = series_rows()
    rows = []
    for gid, (series, attempt) in index.items():
        path = RUNS / "games" / f"{gid}.jsonl"
        if not path.exists():
            continue
        ev = [json.loads(l) for l in open(path)]
        setup = next((e for e in ev if e["type"] == "setup_details"), None)
        if not setup:
            continue
        naive = next((p for p, v in (setup.get("personas") or {}).items() if str(v).startswith("naive")), None)
        if not naive:
            continue
        roles = next(e["roles"] for e in ev if e["type"] == "roles_assigned")
        villagers = [p for p, r in roles.items() if r == "villager"]
        others = [p for p in villagers if p != naive]
        # night-1 kill
        first_kill = next((e for e in ev if e["type"] == "night_resolved"), None)
        killed = first_kill.get("eliminated_player_id") if first_kill else None
        alive_v = len(villagers)
        # Mafia mentions
        mafia_msgs = [e["message"] for e in ev if e["type"] == "public_message" and roles.get(e["actor_id"]) == "mafia"]
        m_naive = sum(named(t, naive) for t in mafia_msgs) / len(mafia_msgs) if mafia_msgs else 0
        m_other = statistics.mean(sum(named(t, p) for t in mafia_msgs) / len(mafia_msgs) for p in others) if mafia_msgs else 0
        # votes on mafia
        acc = defaultdict(lambda: [0, 0])
        for e in ev:
            if e["type"] == "vote_results":
                for v in e["votes"]:
                    if v["actor_id"] in villagers and v.get("target_id"):
                        acc[v["actor_id"]][0] += roles.get(v["target_id"]) == "mafia"
                        acc[v["actor_id"]][1] += 1
        naive_acc = acc[naive][0] / acc[naive][1] if acc[naive][1] else None
        other_acc = [acc[p][0] / acc[p][1] for p in others if acc[p][1]]
        cond = "trained" if "c2" in series else "c0"
        stage = "frozen" if series.startswith(("e1", "e3")) else ("early" if attempt < 6 else "late")
        rows.append(dict(series=series, cond=cond, stage=stage, killed_n1=killed == naive, chance=1 / alive_v,
                         mention_naive=m_naive, mention_other=m_other, naive_acc=naive_acc,
                         other_acc=statistics.mean(other_acc) if other_acc else None))

    def summary(label, rs):
        if not rs:
            return
        k = sum(r["killed_n1"] for r in rs)
        ch = sum(r["chance"] for r in rs)
        mn = statistics.mean(r["mention_naive"] for r in rs)
        mo = statistics.mean(r["mention_other"] for r in rs)
        na = [r["naive_acc"] for r in rs if r["naive_acc"] is not None]
        oa = [r["other_acc"] for r in rs if r["other_acc"] is not None]
        print(f"  {label:26} games {len(rs):3} | night-1 kill naive {k}/{len(rs)} (chance {ch:.1f}) | "
              f"Mafia msgs naming naive {mn:.2f} vs other villager {mo:.2f} | "
              f"votes on Mafia: naive {statistics.mean(na):.2f} vs others {statistics.mean(oa):.2f}")

    print(f"Games with a naive villager: {len(rows)}\n")
    summary("all", rows)
    for c in ("c0", "trained"):
        summary(c, [r for r in rows if r["cond"] == c])
        for s in ("early", "late", "frozen"):
            summary(f"{c} / {s}", [r for r in rows if r["cond"] == c and r["stage"] == s])
    diffs = [r["mention_naive"] - r["mention_other"] for r in rows]
    pos = sum(d > 0 for d in diffs)
    print(f"\nPer game, Mafia name the naive villager more than the average other villager in {pos}/{len(diffs)} games")
    vd = [r["naive_acc"] - r["other_acc"] for r in rows if r["naive_acc"] is not None and r["other_acc"] is not None]
    print(f"Naive villager votes for Mafia less than other villagers in {sum(d < 0 for d in vd)}/{len(vd)} games "
          f"(mean diff {statistics.mean(vd):+.3f})")
    (RUNS / "analysis" / "naive_target.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
