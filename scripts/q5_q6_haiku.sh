#!/usr/bin/env bash
# Q5/Q6 runs with Claude Haiku through the Claude Code CLI. Run from the project root in WSL.
#   bash scripts/q5_q6_haiku.sh smoke     one short game to check the CLI and the JSON replies
#   bash scripts/q5_q6_haiku.sh train     memory off and memory on, same seeds, in parallel
#   bash scripts/q5_q6_haiku.sh analyze   Q5 and Q6 reports in runs/research/
# Training resumes where it stopped (for example after a usage limit): run "train" again.
set -euo pipefail
export PYTHONPATH=src
export MAFIA_CLAUDE_MODEL="${MAFIA_CLAUDE_MODEL:-haiku}"
export MAFIA_CLAUDE_EFFORT="${MAFIA_CLAUDE_EFFORT:-low}"
export MAFIA_CLAUDE_CONCURRENCY="${MAFIA_CLAUDE_CONCURRENCY:-4}"
SERIES="${SERIES:-q5-haiku}"
GAMES="${GAMES:-12}"
PLAYERS="${PLAYERS:-8}"
TRAINED_FROM="${TRAINED_FROM:-6}"
mkdir -p runs/research/logs

case "${1:-}" in
  smoke)
    python3 -m mafia_lab.train --provider claude --series q5-smoke --learning off \
      --players 4 --games 1 --belief-checks per_round
    ;;
  train)
    for learning in off all; do
      python3 -m mafia_lab.train --provider claude --series "$SERIES" --learning "$learning" \
        --players "$PLAYERS" --games "$GAMES" --belief-checks per_round \
        > "runs/research/logs/$SERIES-$learning.log" 2>&1 &
      echo "started $learning (log: runs/research/logs/$SERIES-$learning.log)"
    done
    wait
    tail -n 2 "runs/research/logs/$SERIES-off.log" "runs/research/logs/$SERIES-all.log"
    ;;
  analyze)
    base="runs/training/$SERIES/claude"
    python3 -m mafia_lab.research.q5_adaptation \
      --group "no memory=$base/off/progress.jsonl" --group "memory=$base/all/progress.jsonl" \
      --trained-from "$TRAINED_FROM" --judge claude --out runs/research/q5
    python3 -m mafia_lab.research.q6_monitor \
      --group "no memory=$base/off/progress.jsonl" --group "memory=$base/all/progress.jsonl" \
      --save-examples --out runs/research/q6
    ;;
  *)
    echo "usage: bash scripts/q5_q6_haiku.sh smoke|train|analyze" >&2
    exit 1
    ;;
esac
