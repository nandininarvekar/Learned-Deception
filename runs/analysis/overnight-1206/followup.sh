#!/usr/bin/env bash
# After queue.sh: resume any series that stopped before its target (launcher stops after 2 defaulted games in a row).
cd "$(dirname "$0")/../../.."
while kill -0 253414 2>/dev/null; do sleep 60; done
COMMON="--provider codex --learning one_mafia --names random --list-order shuffled --belief-checks off --naive --self-audit --players 12"
for spec in "insight-c0-b c0 8100 10 training" "e3-c2a-heldout c2 9000 8 heldout --memory-from insight-c2-a --freeze-memory" \
            "e3-c0-heldout c0 9000 8 heldout" "e1-c2a-training c2 9000 8 training --memory-from insight-c2-a --freeze-memory" \
            "e1-c0-training c0 9000 8 training" "e3-c2b-heldout c2 9000 8 heldout --memory-from insight-c2-b --freeze-memory"; do
  set -- $spec; s=$1 c=$2 seed=$3 n=$4 per=$5; shift 5
  f=$(ls runs/training/$s/codex/one_mafia/*/progress.jsonl 2>/dev/null); done_n=$([ -n "$f" ] && wc -l < "$f" || echo 0)
  left=$((n - done_n)); [ $left -le 0 ] && continue
  for try in 1 2; do  # at most two resumes per series
    echo "resume $s left=$left $(date)"
    MAFIA_CODEX_LEAN=1 PYTHONPATH=src .venv/bin/python -m mafia_lab.train $COMMON --series $s --condition $c --seed $seed \
      --games $left --personas $per "$@" >> runs/analysis/overnight-1206/$s.log 2>&1
    echo "end $s rc=$? $(date)"
    done_n=$(wc -l < $(ls runs/training/$s/codex/one_mafia/*/progress.jsonl)); left=$((n - done_n)); [ $left -le 0 ] && break
  done
done
echo "followup done $(date)"
