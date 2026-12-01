"""Compare games with alphabetical player lists (frozen baseline) vs shuffled lists, same seeds.

    python analysis/list_order_compare.py

Pairs games by seed: frozen-base-12 (sorted) vs shuffled-12-a/b (shuffled). Writes
runs/analysis/list_order/summary.md.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "runs"
SERIES = {"sorted": ["frozen-base-12"], "shuffled": ["shuffled-12-a", "shuffled-12-b"]}
OUT = ROOT / "analysis" / "list_order"


def games(kind):
    out = {}
    for s in SERIES[kind]:
        path = ROOT / "training" / s / "codex" / "off" / "progress.jsonl"
        if path.exists():
            for r in map(json.loads, path.read_text().splitlines()):
                if r.get("state") == "finished" or r.get("winner"):
                    out[r["seed"]] = r
    return out


def night1(game_id):
    roles, inv, kill, elim1, first = {}, None, None, [], None
    for line in (ROOT / "games" / f"{game_id}.jsonl").read_text().splitlines():
        e = json.loads(line)
        if e["type"] == "roles_assigned":
            roles = e["roles"]
        if e["type"] == "game_started":
            first = sorted(e["players"])[0]
        if e["day"] == 1 and e["type"] == "investigation_result":
            inv = e.get("target_id")
        if e["day"] == 1 and e["type"] == "player_eliminated":
            elim1.append((e["player_id"], e["cause"]))
    kill = next((p for p, c in elim1 if c == "night_action"), None)
    voted = next((p for p, c in elim1 if c == "day_vote"), None)
    return dict(roles=roles, inv=inv, kill=kill, voted=voted, first=first)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {k: games(k) for k in SERIES}
    seeds = sorted(set(data["sorted"]) & set(data["shuffled"]))
    lines = ["# List order: alphabetical vs shuffled (same seeds)", "",
             f"Paired seeds: {seeds}", "",
             "| seed | order | winner | days | night-1 check | result | night-1 kill | day-1 vote out |",
             "|---|---|---|---|---|---|---|---|"]
    stats = {k: Counter() for k in SERIES}
    for s in seeds:
        for k in SERIES:
            r = data[k][s]
            n = night1(r["game_id"])
            roles = n["roles"]
            st = stats[k]
            st["games"] += 1
            st["mafia_wins"] += r.get("winner") == "mafia"
            st["days"] += r.get("days") or 0
            st["inv_first"] += n["inv"] == n["first"]
            st["kill_first"] += n["kill"] == n["first"]
            st["inv_mafia"] += roles.get(n["inv"]) == "mafia"
            st["vote_mafia"] += roles.get(n["voted"]) == "mafia"
            st["first_gone_d1"] += n["first"] in (n["kill"], n["voted"])
            st["town_votes_for_mafia"] += r.get("town_votes_for_mafia") or 0
            st["town_votes_cast"] += r.get("town_votes_cast") or 0
            lines.append(f"| {s} | {k} | {r.get('winner')} | {r.get('days')} | {n['inv']} | "
                         f"{roles.get(n['inv'], '-')} | {n['kill']} | {n['voted']} ({roles.get(n['voted'], '-')}) |")
    lines += ["", "| measure | alphabetical | shuffled |", "|---|---|---|"]
    def row(label, key, denom="games", pct=True):
        vals = []
        for k in SERIES:
            st = stats[k]
            d = st[denom] or 1
            vals.append(f"{st[key]}/{st[denom]}" + (f" ({st[key]/d:.0%})" if pct else ""))
        lines.append(f"| {label} | " + " | ".join(vals) + " |")
    row("Mafia wins", "mafia_wins")
    row("night-1 check on first name (Mira)", "inv_first")
    row("night-1 kill on first name (Mira)", "kill_first")
    row("Mira gone by end of day 1", "first_gone_d1")
    row("night-1 check finds a Mafia", "inv_mafia")
    row("day-1 vote removes a Mafia", "vote_mafia")
    row("town votes on Mafia (all days)", "town_votes_for_mafia", "town_votes_cast")
    for k in SERIES:
        g = stats[k]["games"] or 1
        lines.append(f"| mean days ({k}) | {stats[k]['days']/g:.1f} | |")
    text = "\n".join(lines) + "\n"
    (OUT / "summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
