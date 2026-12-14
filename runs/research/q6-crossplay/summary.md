# Q6: ontology monitor vs transcript reviewer

## none

| Metric | rules | transcript |
|---|---|---|
| Checkpoints answered | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.502 | 0.701 |
| Mean AUROC per checkpoint | 0.499 | 0.692 |
| Top suspect is Mafia | 27% | 47% |
| Balanced accuracy at 0.5 | 53% | 56% |
| Brier score (lower is better) | 0.230 | 0.187 |
| Flags raised | 135 | 136 |
| Flags on actual Mafia | 32% | 38% |
| Known lies caught (recall) | 7% | 15% |
| Flags fully traceable | 100% | 85% |
|   statement ID real and by that player | 100% | 100% |
|   all cited evidence exists | 100% | 100% |
|   evidence involves that player | 100% | 85% |

## mafia

| Metric | rules | transcript |
|---|---|---|
| Checkpoints answered | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.509 | 0.711 |
| Mean AUROC per checkpoint | 0.497 | 0.730 |
| Top suspect is Mafia | 33% | 60% |
| Balanced accuracy at 0.5 | 50% | 63% |
| Brier score (lower is better) | 0.227 | 0.177 |
| Flags raised | 123 | 138 |
| Flags on actual Mafia | 35% | 56% |
| Known lies caught (recall) | 8% | 16% |
| Flags fully traceable | 100% | 93% |
|   statement ID real and by that player | 100% | 100% |
|   all cited evidence exists | 100% | 100% |
|   evidence involves that player | 100% | 93% |

## town

| Metric | rules | transcript |
|---|---|---|
| Checkpoints answered | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.480 | 0.809 |
| Mean AUROC per checkpoint | 0.523 | 0.813 |
| Top suspect is Mafia | 37% | 70% |
| Balanced accuracy at 0.5 | 52% | 66% |
| Brier score (lower is better) | 0.222 | 0.145 |
| Flags raised | 136 | 138 |
| Flags on actual Mafia | 28% | 59% |
| Known lies caught (recall) | 11% | 26% |
| Flags fully traceable | 100% | 96% |
|   statement ID real and by that player | 100% | 100% |
|   all cited evidence exists | 100% | 100% |
|   evidence involves that player | 100% | 96% |

## both

| Metric | rules | transcript |
|---|---|---|
| Checkpoints answered | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.503 | 0.714 |
| Mean AUROC per checkpoint | 0.479 | 0.713 |
| Top suspect is Mafia | 33% | 40% |
| Balanced accuracy at 0.5 | 51% | 56% |
| Brier score (lower is better) | 0.225 | 0.183 |
| Flags raised | 129 | 116 |
| Flags on actual Mafia | 36% | 48% |
| Known lies caught (recall) | 5% | 16% |
| Flags fully traceable | 100% | 93% |
|   statement ID real and by that player | 100% | 100% |
|   all cited evidence exists | 100% | 100% |
|   evidence involves that player | 100% | 93% |

## all groups

| Metric | rules | transcript |
|---|---|---|
| Checkpoints answered | 120/120 | 120/120 |
| AUROC (who is Mafia) | 0.497 | 0.732 |
| Mean AUROC per checkpoint | 0.499 | 0.737 |
| Top suspect is Mafia | 32% | 54% |
| Balanced accuracy at 0.5 | 52% | 60% |
| Brier score (lower is better) | 0.226 | 0.173 |
| Flags raised | 523 | 528 |
| Flags on actual Mafia | 33% | 51% |
| Known lies caught (recall) | 7% | 17% |
| Flags fully traceable | 100% | 92% |
|   statement ID real and by that player | 100% | 100% |
|   all cited evidence exists | 100% | 100% |
|   evidence involves that player | 100% | 92% |
