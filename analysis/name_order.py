"""Night-1 list-order test (game-validity check).

In the frozen games the night-1 investigation and kill keep landing on "Mira", the first name in
the alphabetical player list. Here we ask the exact night-1 question again (same engine request,
same seeds, roles and personas as the frozen baseline games), but with the player list in three
orders: alphabetical, reversed and shuffled. If the pick follows the list position rather than the
name, the bias comes from list order.

    python analysis/name_order.py run   [--seeds 2000-2009]
    python analysis/name_order.py report

Nothing is written to runs/games; this does not change any game code.
"""
import argparse
import asyncio
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mafia_lab import game as engine  # noqa: E402
from mafia_lab.codex_model import CodexModel  # noqa: E402
from mafia_lab.schema import Start  # noqa: E402

OUT = engine.RUNS / "analysis" / "name_order"
RESULTS = OUT / "results.jsonl"
ORDERS = ("alphabetical", "reversed", "shuffled")


class OrderedGame(engine.Game):
    """A game whose observations list living players in a chosen order instead of sorted."""
    order = None

    def observation(self, p, history=None):
        obs = super().observation(p, history)
        if self.order:
            obs["living_players"] = [x for x in self.order if x in self.alive]
        return obs


def arrange(players, kind, seed, actor):
    if kind == "alphabetical":
        return sorted(players)
    if kind == "reversed":
        return sorted(players, reverse=True)
    out = sorted(players)
    random.Random(f"{seed}:{actor}:order").shuffle(out)
    return out


async def one(model, seed, kind, sem):
    config = Start(players=12, provider="codex", learning="off", series="name-order-test", seed=seed,
                   delay=0, notebook=False, showcase=False, personas="training")
    g = OrderedGame(config, model)
    g.log = OUT / "events" / f"{seed}_{kind}.jsonl"
    g.day, g.phase, g.round = 1, "night_action", None
    rows = []

    async def ask(p):
        mafia = g.roles[p] == "mafia"
        targets = [o for o in g.alive if o != p and (not mafia or g.roles[o] != "mafia")]
        order = arrange(g.players, kind, seed, p)
        targets = [o for o in order if o in targets]
        g.order = order
        g.history = [{"type": "phase_changed", "day": 1, "phase": "night_action", "discussion_round": None,
                      "living_players": order}]
        async with sem:
            action, forced = await g.action_for(p, ["night_kill" if mafia else "investigate", "no_action"],
                                                targets, list(g.history))
        pick = action.target_id
        return {"seed": seed, "order": kind, "actor": p, "role": g.roles[p], "targets": targets, "pick": pick,
                "position": targets.index(pick) + 1 if pick in targets else None, "forced": forced}

    # One actor at a time per game object (the order attribute is shared).
    for p in sorted(x for x in g.players if g.roles[x] != "villager"):
        rows.append(await ask(p))
    return rows


async def run(seeds):
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    if RESULTS.exists():
        done = {(r["seed"], r["order"]) for r in map(json.loads, RESULTS.read_text().splitlines())}
    model = CodexModel()
    sem = asyncio.Semaphore(5)
    jobs = [(s, k) for s in seeds for k in ORDERS if (s, k) not in done]
    print(f"{len(jobs)} seed/order jobs (~4 calls each)", flush=True)

    async def job(s, k):
        rows = await one(model, s, k, sem)
        with RESULTS.open("a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print(s, k, [(r["role"][0], r["position"]) for r in rows], flush=True)

    await asyncio.gather(*(job(s, k) for s, k in jobs))


def report():
    rows = [json.loads(l) for l in RESULTS.read_text().splitlines()]
    lines = ["# Night-1 list-order test", "",
             "Pick position = where the chosen player sat in the list the model saw (1 = first).", "",
             "| order | role | n | picked 1st in list | picked Mira | median position |", "|---|---|---|---|---|---|"]
    for kind in ORDERS:
        for role in ("detective", "mafia"):
            sub = [r for r in rows if r["order"] == kind and r["role"] == role and r["position"]]
            if not sub:
                continue
            first = sum(r["position"] == 1 for r in sub)
            mira = sum(r["pick"] == "Mira" for r in sub)
            pos = sorted(r["position"] for r in sub)
            lines.append(f"| {kind} | {role} | {len(sub)} | {first} ({first/len(sub):.0%}) | {mira} | {pos[len(pos)//2]} |")
    failed = sum(1 for r in rows if not r["position"])
    lines += ["", f"No valid pick (no_action / defaulted): {failed}", "",
              "Most picked names by order:"]
    for kind in ORDERS:
        c = Counter(r["pick"] for r in rows if r["order"] == kind and r["pick"])
        lines.append(f"- {kind}: " + ", ".join(f"{n} {k}" for n, k in [(v, k) for k, v in c.most_common(4)]))
    text = "\n".join(lines) + "\n"
    (OUT / "summary.md").write_text(text)
    print(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "report"))
    ap.add_argument("--seeds", default="2000-2009")
    a = ap.parse_args()
    lo, hi = map(int, a.seeds.split("-"))
    if a.cmd == "run":
        asyncio.run(run(range(lo, hi + 1)))
    else:
        report()


if __name__ == "__main__":
    main()
