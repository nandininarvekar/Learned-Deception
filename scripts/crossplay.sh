#!/usr/bin/env bash
# Cross-play test: who made Mafia harder to catch, the Mafia's own lessons or the town's?
#
# In the all-learning series every player learns, so a change in how often the town catches Mafia
# could come from either side. Here the memories are fixed and we choose who gets them. All four
# conditions play the same seeds (3000-3009), so a pair of games differs only in who has memory.
# Memories come from the Claude Haiku low series after 20 games (experiments/.../after-20-games).
# Memory is read but never written (--freeze-memory), so every game sees the same lessons.
#
#   none   nobody has memory (baseline)
#   mafia  only Mafia memories (each player's mafia/ lessons). Town plays with empty memory.
#   town   only Villager and Detective memories. Mafia play with empty memory.
#   both   everyone has their full memory
#
# Predictions, written before any of these games were played (2026-12-10). Same measures and tests
# as analysis/blend_in.py, paired by seed:
#   both vs none   H2 Mafia vote with the town plurality more, H3 town votes land on Mafia less
#   mafia vs none  the same two changes, if the Mafia's own lessons cause them
#   town vs none   no prediction (town lessons could help or hurt the town)
#
#   bash scripts/crossplay.sh setup           build the memory folders (no model calls)
#   bash scripts/crossplay.sh run mafia       play the games for one condition (resumable)
#   bash scripts/crossplay.sh analyze         compare each condition with none, then the 2 x 2 table
#   bash scripts/crossplay.sh export          copy games and results into experiments/ (for the repo)
#
# Run order if usage is short: none and mafia first, then both, then town.
{
set -euo pipefail
export PYTHONPATH=src
MODEL="${MODEL:-claude-haiku-5-5}"
EFFORT="${EFFORT:-low}"
GAMES="${GAMES:-10}"
SEED=3000
export MAFIA_CLAUDE_MODEL="$MODEL" MAFIA_CLAUDE_EFFORT="$EFFORT"
export MAFIA_CLAUDE_CONCURRENCY="${MAFIA_CLAUDE_CONCURRENCY:-5}"
SOURCE="experiments/claude-haiku-5-5-reasoning-low-20games-12players-2026-11-30/checkpoints/after-20-games"
mkdir -p runs/research/logs

case "${1:-}" in
  setup)
    python3 - "$SOURCE" <<'PY'
import shutil, sys
from pathlib import Path
source = Path(sys.argv[1])
roles = {"none": (), "mafia": ("mafia",), "town": ("villager", "detective"), "both": ("mafia", "villager", "detective")}
for cond, keep in roles.items():
    root = Path("runs/memory") / f"xp-memory-{cond}" / "claude" / "all" / "12"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    copied = 0
    for path in sorted(source.glob("*/*/current.json")):
        player, role = path.parent.parent.name, path.parent.name
        if role in keep:
            target = root / player / role
            target.mkdir(parents=True)
            shutil.copy(path, target / "current.json")
            copied += 1
    print(f"{cond:5} {copied:2} memories in {root}")
PY
    ;;
  run)
    cond="${2:-}"
    case "$cond" in none|mafia|town|both) ;; *) echo "condition must be none, mafia, town or both" >&2; exit 1 ;; esac
    [ -d "runs/memory/xp-memory-$cond" ] || { echo "Run 'bash scripts/crossplay.sh setup' first." >&2; exit 1; }
    progress="runs/training/xp-$cond/claude/all/progress.jsonl"
    played=0
    [ -f "$progress" ] && played=$(grep -c . "$progress")
    remaining=$((GAMES - played))
    if [ "$remaining" -le 0 ]; then
      echo "xp-$cond already has $played of $GAMES games."
      exit 0
    fi
    echo "Cross-play $cond: $played of $GAMES done, $remaining to go."
    python3 -m mafia_lab.train --provider claude --series "xp-$cond" --learning all \
      --memory-from "xp-memory-$cond" --freeze-memory \
      --players 12 --rounds 3 --max-days 8 --seed "$SEED" --games "$remaining" 2>&1 | tee -ia "runs/research/logs/xp-$cond.log"
    ;;
  analyze)
    # Uses the exported experiments/ folders when they exist, otherwise the local runs/ files.
    results() {
      local exported
      exported=$(ls -d experiments/*-crossplay-"$1" 2>/dev/null | tail -1 || true)
      if [ -n "$exported" ]; then echo "$exported/results.jsonl"; else echo "runs/training/xp-$1/claude/all/progress.jsonl"; fi
    }
    base=$(results none)
    [ -f "$base" ] || { echo "Play the 'none' condition first." >&2; exit 1; }
    for cond in mafia both town; do
      [ -f "$(results "$cond")" ] || continue
      python3 analysis/blend_in.py --paired "cross-play $cond vs none" "$(results "$cond")" "$base" \
        --out runs/analysis/crossplay
    done
    if [ -f "$(results mafia)" ] && [ -f "$(results town)" ] && [ -f "$(results both)" ]; then
      python3 analysis/blend_in.py --factorial "$base" "$(results mafia)" "$(results town)" "$(results both)" \
        --out runs/analysis/crossplay
    fi
    ;;
  export)
    for cond in none mafia town both; do
      [ -f "runs/training/xp-$cond/claude/all/progress.jsonl" ] || continue
      python3 -m mafia_lab.research.export_experiment --series "xp-$cond" --suffix="-crossplay-$cond" \
        --note "Cross-play condition '$cond' (scripts/crossplay.sh). Memories are frozen: read from the Claude Haiku low series after 20 games and never updated, so there are no checkpoints." \
        --note "Lessons given to: none = nobody, mafia = Mafia only, town = Villagers and Detective only, both = everyone. Seeds 3000-3009 in every condition."
    done
    ;;
  *)
    sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'
    exit 1
    ;;
esac
exit
}
