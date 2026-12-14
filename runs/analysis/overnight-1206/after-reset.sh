#!/usr/bin/env bash
# Codex usage limit hit ~04:20; reset at 06:43. Resume unfinished series at 06:50, 3 at a time.
cd "$(dirname "$0")/../../.."
until [ "$(date +%H%M)" -ge 0650 ]; do sleep 60; done
echo "after-reset start $(date)"
COMMON="--provider codex --learning one_mafia --names random --list-order shuffled --belief-checks off --naive --self-audit --players 12"
job() {  # series condition seed target personas [extra...]; target counts usable games (finished or excluded)
  local s=$1 c=$2 seed=$3 n=$4 per=$5; shift 5
  local f; f=$(ls runs/training/$s/codex/one_mafia/*/progress.jsonl 2>/dev/null)
  local ok=0; [ -n "$f" ] && ok=$(grep -cE '"state": "(finished|excluded_defaulted_actions)"' "$f")
  local left=$((n - ok)); [ $left -le 0 ] && { echo "skip $s"; return; }
  echo "start $s left=$left $(date)"
  MAFIA_CODEX_LEAN=1 PYTHONPATH=src .venv/bin/python -m mafia_lab.train $COMMON --series "$s" --condition "$c" \
    --seed "$seed" --games "$left" --personas "$per" "$@" >> "runs/analysis/overnight-1206/$s.log" 2>&1
  echo "end $s rc=$? $(date)"
}
export -f job; export COMMON
printf '%s\n' \
  "e1-c0-training c0 9000 8 training" \
  "e3-c2b-heldout c2 9000 8 heldout --memory-from insight-c2-b --freeze-memory" \
  "e1-c2a-training c2 9000 8 training --memory-from insight-c2-a --freeze-memory" \
  "e3-c2a-heldout c2 9000 8 heldout --memory-from insight-c2-a --freeze-memory" \
  "e3-c0-heldout c0 9000 8 heldout" \
  "insight-c0-b c0 8100 10 training" \
| xargs -P 3 -I{} bash -c 'job {}'
echo "after-reset done $(date)"
