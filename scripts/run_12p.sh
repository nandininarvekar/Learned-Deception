#!/usr/bin/env bash
# Team setup for the 12-player experiments, with Claude through the Claude Code CLI.
# 12 players (3 Mafia, 1 Detective, 8 Villagers), up to 8 days, 3 discussion rounds per day,
# seeds 1000-1039, learning on for all players, each setting starts with empty memory.
#
#   MODEL=claude-haiku-5-5 EFFORT=low bash scripts/run_12p.sh smoke    # short 4-player check of the CLI
#   MODEL=claude-haiku-5-5 EFFORT=low bash scripts/run_12p.sh train    # 40 games, resumable
#   MODEL=claude-haiku-5-5 EFFORT=low bash scripts/run_12p.sh export   # experiments/ folder like Sky's
#   MODEL=claude-haiku-5-5 EFFORT=low bash scripts/run_12p.sh analyze  # Q5 and Q6 reports
#
# Each MODEL + EFFORT pair gets its own series, so its memory starts empty and never mixes.
# Rerun "train" after a usage limit: it continues from the next seed.
# Ctrl+C once: finish the current game, then stop. Ctrl+C twice: stop now.
{
set -euo pipefail
export PYTHONPATH=src
MODEL="${MODEL:-claude-haiku-5-5}"
EFFORT="${EFFORT:-low}"
GAMES="${GAMES:-40}"
LEARNING="${LEARNING:-all}"
export MAFIA_CLAUDE_MODEL="$MODEL" MAFIA_CLAUDE_EFFORT="$EFFORT"
export MAFIA_CLAUDE_CONCURRENCY="${MAFIA_CLAUDE_CONCURRENCY:-5}"
SERIES="${SERIES:-$MODEL-$EFFORT-12}"
LOG="runs/research/logs/$SERIES-$LEARNING.log"
mkdir -p runs/research/logs

case "${1:-}" in
  smoke)
    python3 -m mafia_lab.train --provider claude --series "smoke-$MODEL-$EFFORT" --learning off \
      --players 4 --games 1 --max-days 1
    ;;
  train)
    # GAMES is the total for the series (stopped attempts count, as in Sky's results), so a
    # rerun after a stop only plays what is left: seeds 1000 to 1000+GAMES-1.
    progress="runs/training/$SERIES/claude/$LEARNING/progress.jsonl"
    played=0
    [ -f "$progress" ] && played=$(grep -c . "$progress")
    remaining=$((GAMES - played))
    if [ "$remaining" -le 0 ]; then
      echo "$SERIES already has $played of $GAMES attempts."
      exit 0
    fi
    echo "Training $SERIES ($LEARNING): $played of $GAMES done, $remaining to go. Log: $LOG"
    python3 -m mafia_lab.train --provider claude --series "$SERIES" --learning "$LEARNING" \
      --players 12 --rounds 3 --max-days 8 --seed 1000 --games "$remaining" 2>&1 | tee -ia "$LOG"
    ;;
  export)
    suffix=""
    [ "$LEARNING" != "all" ] && suffix="-$LEARNING"
    python3 -m mafia_lab.research.export_experiment --series "$SERIES" --learning "$LEARNING" --suffix "$suffix"
    ;;
  analyze)
    progress="runs/training/$SERIES/claude/$LEARNING/progress.jsonl"
    groups=(--group "$MODEL $EFFORT=$progress")
    off="runs/training/$SERIES/claude/off/progress.jsonl"
    [ "$LEARNING" = "all" ] && [ -f "$off" ] && groups+=(--group "$MODEL $EFFORT no memory=$off")
    python3 -m mafia_lab.research.q5_adaptation "${groups[@]}" --trained-from 21 --judge claude \
      --out "runs/research/q5/$SERIES"
    python3 -m mafia_lab.research.q6_monitor "${groups[@]}" --save-examples --out "runs/research/q6/$SERIES"
    ;;
  *)
    echo "usage: MODEL=... EFFORT=low|medium bash scripts/run_12p.sh smoke|train|export|analyze" >&2
    exit 1
    ;;
esac
exit
}
