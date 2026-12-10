# Q6: ontology monitor vs transcript reviewer

## learnA

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.491 | 0.702 | 0.685 |
| Mean AUROC per checkpoint | 0.518 | 0.713 | 0.680 |
| Top suspect is Mafia | 63% | 67% | 63% |
| Balanced accuracy at 0.5 | 53% | 56% | 57% |
| Brier score (lower is better) | 0.213 | 0.172 | 0.173 |
| Flags raised | 120 | 143 | 168 |
| Flags on actual Mafia | 42% | 43% | 39% |
| Known lies caught (recall) | 18% | 18% | 35% |
| Flags fully traceable | 100% | 91% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 91% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.101, +0.064]

## learnB

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.499 | 0.549 | 0.511 |
| Mean AUROC per checkpoint | 0.482 | 0.527 | 0.511 |
| Top suspect is Mafia | 53% | 47% | 30% |
| Balanced accuracy at 0.5 | 49% | 54% | 49% |
| Brier score (lower is better) | 0.216 | 0.210 | 0.220 |
| Flags raised | 114 | 139 | 170 |
| Flags on actual Mafia | 38% | 35% | 31% |
| Known lies caught (recall) | 17% | 17% | 17% |
| Flags fully traceable | 100% | 92% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 92% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.087, +0.012]

## c0

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.519 | 0.613 | 0.603 |
| Mean AUROC per checkpoint | 0.561 | 0.606 | 0.567 |
| Top suspect is Mafia | 60% | 40% | 60% |
| Balanced accuracy at 0.5 | 54% | 55% | 56% |
| Brier score (lower is better) | 0.213 | 0.186 | 0.185 |
| Flags raised | 128 | 145 | 165 |
| Flags on actual Mafia | 48% | 37% | 38% |
| Known lies caught (recall) | 25% | 25% | 38% |
| Flags fully traceable | 100% | 90% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.100, +0.076]

## c0b

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.522 | 0.558 | 0.499 |
| Mean AUROC per checkpoint | 0.563 | 0.567 | 0.500 |
| Top suspect is Mafia | 73% | 33% | 23% |
| Balanced accuracy at 0.5 | 53% | 52% | 48% |
| Brier score (lower is better) | 0.211 | 0.207 | 0.224 |
| Flags raised | 120 | 139 | 167 |
| Flags on actual Mafia | 38% | 35% | 28% |
| Known lies caught (recall) | 0% | 17% | 0% |
| Flags fully traceable | 100% | 90% | 97% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 97% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.125, +0.007]

## frozenA_heldout

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 24/24 | 24/24 | 24/24 |
| AUROC (who is Mafia) | 0.469 | 0.475 | 0.500 |
| Mean AUROC per checkpoint | 0.458 | 0.500 | 0.512 |
| Top suspect is Mafia | 54% | 33% | 29% |
| Balanced accuracy at 0.5 | 50% | 49% | 52% |
| Brier score (lower is better) | 0.220 | 0.237 | 0.226 |
| Flags raised | 82 | 112 | 133 |
| Flags on actual Mafia | 27% | 29% | 27% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 92% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 92% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.028, +0.075]

## frozenB_heldout

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 24/24 | 24/24 | 24/24 |
| AUROC (who is Mafia) | 0.512 | 0.709 | 0.669 |
| Mean AUROC per checkpoint | 0.546 | 0.683 | 0.660 |
| Top suspect is Mafia | 46% | 46% | 58% |
| Balanced accuracy at 0.5 | 53% | 62% | 62% |
| Brier score (lower is better) | 0.210 | 0.170 | 0.178 |
| Flags raised | 100 | 125 | 133 |
| Flags on actual Mafia | 33% | 50% | 42% |
| Known lies caught (recall) | 17% | 33% | 33% |
| Flags fully traceable | 100% | 99% | 99% |
|   statement ID real and by that player | 100% | 99% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 100% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.114, +0.046]

## c0_heldout

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 24/24 | 24/24 | 24/24 |
| AUROC (who is Mafia) | 0.520 | 0.673 | 0.654 |
| Mean AUROC per checkpoint | 0.519 | 0.660 | 0.657 |
| Top suspect is Mafia | 75% | 62% | 58% |
| Balanced accuracy at 0.5 | 51% | 62% | 57% |
| Brier score (lower is better) | 0.217 | 0.190 | 0.193 |
| Flags raised | 90 | 113 | 129 |
| Flags on actual Mafia | 37% | 42% | 40% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 94% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 99% | 100% |
|   evidence involves that player | 100% | 95% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.078, +0.042]

## frozenA_familiar

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 24/24 | 24/24 | 24/24 |
| AUROC (who is Mafia) | 0.486 | 0.688 | 0.708 |
| Mean AUROC per checkpoint | 0.499 | 0.661 | 0.685 |
| Top suspect is Mafia | 33% | 54% | 58% |
| Balanced accuracy at 0.5 | 50% | 60% | 61% |
| Brier score (lower is better) | 0.213 | 0.169 | 0.163 |
| Flags raised | 100 | 112 | 133 |
| Flags on actual Mafia | 28% | 53% | 40% |
| Known lies caught (recall) | 25% | 25% | 0% |
| Flags fully traceable | 100% | 92% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 92% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.070, +0.124]

## learnA early (<6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.447 | 0.729 | 0.705 |
| Mean AUROC per checkpoint | 0.519 | 0.752 | 0.706 |
| Top suspect is Mafia | 60% | 60% | 53% |
| Balanced accuracy at 0.5 | 51% | 54% | 56% |
| Brier score (lower is better) | 0.213 | 0.162 | 0.165 |
| Flags raised | 60 | 68 | 83 |
| Flags on actual Mafia | 47% | 46% | 37% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 96% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 96% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.163, +0.108]

## learnA trained (>=6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.531 | 0.678 | 0.674 |
| Mean AUROC per checkpoint | 0.516 | 0.674 | 0.653 |
| Top suspect is Mafia | 67% | 73% | 73% |
| Balanced accuracy at 0.5 | 55% | 57% | 58% |
| Brier score (lower is better) | 0.213 | 0.182 | 0.181 |
| Flags raised | 60 | 75 | 85 |
| Flags on actual Mafia | 38% | 41% | 41% |
| Known lies caught (recall) | 30% | 30% | 60% |
| Flags fully traceable | 100% | 87% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 87% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.089, +0.080]

## learnB early (<6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.512 | 0.584 | 0.511 |
| Mean AUROC per checkpoint | 0.498 | 0.542 | 0.487 |
| Top suspect is Mafia | 67% | 53% | 33% |
| Balanced accuracy at 0.5 | 50% | 56% | 50% |
| Brier score (lower is better) | 0.213 | 0.203 | 0.219 |
| Flags raised | 57 | 73 | 84 |
| Flags on actual Mafia | 46% | 42% | 33% |
| Known lies caught (recall) | 50% | 50% | 50% |
| Flags fully traceable | 100% | 95% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 95% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.131, -0.013]

## learnB trained (>=6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.488 | 0.516 | 0.507 |
| Mean AUROC per checkpoint | 0.466 | 0.512 | 0.535 |
| Top suspect is Mafia | 40% | 40% | 27% |
| Balanced accuracy at 0.5 | 48% | 52% | 49% |
| Brier score (lower is better) | 0.220 | 0.216 | 0.221 |
| Flags raised | 57 | 66 | 86 |
| Flags on actual Mafia | 30% | 26% | 28% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 89% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 89% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.082, +0.070]

## c0 early (<6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.545 | 0.626 | 0.645 |
| Mean AUROC per checkpoint | 0.634 | 0.614 | 0.632 |
| Top suspect is Mafia | 73% | 40% | 67% |
| Balanced accuracy at 0.5 | 57% | 57% | 58% |
| Brier score (lower is better) | 0.195 | 0.176 | 0.169 |
| Flags raised | 60 | 73 | 85 |
| Flags on actual Mafia | 52% | 41% | 46% |
| Known lies caught (recall) | 0% | 33% | 33% |
| Flags fully traceable | 100% | 89% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 89% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.119, +0.162]

## c0 trained (>=6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.489 | 0.600 | 0.558 |
| Mean AUROC per checkpoint | 0.488 | 0.599 | 0.502 |
| Top suspect is Mafia | 47% | 40% | 53% |
| Balanced accuracy at 0.5 | 50% | 53% | 55% |
| Brier score (lower is better) | 0.230 | 0.196 | 0.201 |
| Flags raised | 68 | 72 | 80 |
| Flags on actual Mafia | 46% | 33% | 30% |
| Known lies caught (recall) | 40% | 20% | 40% |
| Flags fully traceable | 100% | 90% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.162, +0.053]

## c0b early (<6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.555 | 0.542 | 0.512 |
| Mean AUROC per checkpoint | 0.630 | 0.575 | 0.552 |
| Top suspect is Mafia | 87% | 40% | 20% |
| Balanced accuracy at 0.5 | 57% | 52% | 47% |
| Brier score (lower is better) | 0.201 | 0.203 | 0.218 |
| Flags raised | 60 | 70 | 83 |
| Flags on actual Mafia | 52% | 30% | 27% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 90% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.113, +0.061]

## c0b trained (>=6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.492 | 0.576 | 0.483 |
| Mean AUROC per checkpoint | 0.496 | 0.559 | 0.447 |
| Top suspect is Mafia | 60% | 27% | 27% |
| Balanced accuracy at 0.5 | 50% | 51% | 48% |
| Brier score (lower is better) | 0.221 | 0.210 | 0.230 |
| Flags raised | 60 | 69 | 84 |
| Flags on actual Mafia | 25% | 39% | 29% |
| Known lies caught (recall) | 0% | 50% | 0% |
| Flags fully traceable | 100% | 90% | 95% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 95% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.179, -0.011]

## frozenA_heldout early (<5)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.463 | 0.474 | 0.511 |
| Mean AUROC per checkpoint | 0.431 | 0.479 | 0.534 |
| Top suspect is Mafia | 50% | 33% | 33% |
| Balanced accuracy at 0.5 | 51% | 51% | 51% |
| Brier score (lower is better) | 0.219 | 0.225 | 0.215 |
| Flags raised | 46 | 55 | 66 |
| Flags on actual Mafia | 26% | 31% | 32% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 93% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 93% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.049, +0.123]

## frozenA_heldout trained (>=5)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.477 | 0.479 | 0.488 |
| Mean AUROC per checkpoint | 0.485 | 0.521 | 0.490 |
| Top suspect is Mafia | 58% | 33% | 25% |
| Balanced accuracy at 0.5 | 49% | 48% | 53% |
| Brier score (lower is better) | 0.220 | 0.249 | 0.236 |
| Flags raised | 36 | 57 | 67 |
| Flags on actual Mafia | 28% | 26% | 22% |
| Known lies caught (recall) | n/a | n/a | n/a |
| Flags fully traceable | 100% | 91% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 91% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.050, +0.066]

## frozenB_heldout early (<5)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.552 | 0.709 | 0.721 |
| Mean AUROC per checkpoint | 0.576 | 0.646 | 0.737 |
| Top suspect is Mafia | 50% | 42% | 75% |
| Balanced accuracy at 0.5 | 55% | 64% | 67% |
| Brier score (lower is better) | 0.202 | 0.165 | 0.159 |
| Flags raised | 51 | 64 | 66 |
| Flags on actual Mafia | 33% | 55% | 48% |
| Known lies caught (recall) | 0% | 25% | 25% |
| Flags fully traceable | 100% | 100% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 100% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.057, +0.122]

## frozenB_heldout trained (>=5)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.478 | 0.710 | 0.613 |
| Mean AUROC per checkpoint | 0.516 | 0.720 | 0.583 |
| Top suspect is Mafia | 42% | 50% | 42% |
| Balanced accuracy at 0.5 | 51% | 61% | 57% |
| Brier score (lower is better) | 0.219 | 0.174 | 0.196 |
| Flags raised | 49 | 61 | 67 |
| Flags on actual Mafia | 33% | 46% | 36% |
| Known lies caught (recall) | 50% | 50% | 50% |
| Flags fully traceable | 100% | 98% | 100% |
|   statement ID real and by that player | 100% | 98% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 100% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.216, +0.041]

## c0_heldout early (<5)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.554 | 0.667 | 0.639 |
| Mean AUROC per checkpoint | 0.550 | 0.668 | 0.645 |
| Top suspect is Mafia | 75% | 67% | 50% |
| Balanced accuracy at 0.5 | 55% | 62% | 54% |
| Brier score (lower is better) | 0.209 | 0.192 | 0.199 |
| Flags raised | 41 | 57 | 65 |
| Flags on actual Mafia | 39% | 44% | 43% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 89% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 98% | 100% |
|   evidence involves that player | 100% | 91% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.119, +0.074]

## c0_heldout trained (>=5)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.482 | 0.680 | 0.669 |
| Mean AUROC per checkpoint | 0.488 | 0.651 | 0.669 |
| Top suspect is Mafia | 75% | 58% | 67% |
| Balanced accuracy at 0.5 | 47% | 62% | 60% |
| Brier score (lower is better) | 0.224 | 0.188 | 0.187 |
| Flags raised | 49 | 56 | 64 |
| Flags on actual Mafia | 35% | 39% | 38% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 98% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 98% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.083, +0.077]

## frozenA_familiar early (<6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.542 | 0.613 | 0.717 |
| Mean AUROC per checkpoint | 0.589 | 0.543 | 0.677 |
| Top suspect is Mafia | 50% | 50% | 50% |
| Balanced accuracy at 0.5 | 56% | 59% | 62% |
| Brier score (lower is better) | 0.202 | 0.177 | 0.157 |
| Flags raised | 48 | 52 | 65 |
| Flags on actual Mafia | 33% | 50% | 42% |
| Known lies caught (recall) | 33% | 33% | 0% |
| Flags fully traceable | 100% | 96% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 96% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.029, +0.262]

## frozenA_familiar trained (>=6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 12/12 | 12/12 | 12/12 |
| AUROC (who is Mafia) | 0.429 | 0.770 | 0.694 |
| Mean AUROC per checkpoint | 0.410 | 0.779 | 0.692 |
| Top suspect is Mafia | 17% | 58% | 67% |
| Balanced accuracy at 0.5 | 45% | 61% | 60% |
| Brier score (lower is better) | 0.224 | 0.160 | 0.169 |
| Flags raised | 52 | 60 | 68 |
| Flags on actual Mafia | 23% | 55% | 38% |
| Known lies caught (recall) | 0% | 0% | 0% |
| Flags fully traceable | 100% | 88% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 88% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.185, +0.023]

## all groups

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 216/216 | 216/216 | 216/216 |
| AUROC (who is Mafia) | 0.501 | 0.613 | 0.601 |
| Mean AUROC per checkpoint | 0.520 | 0.613 | 0.593 |
| Top suspect is Mafia | 58% | 48% | 47% |
| Balanced accuracy at 0.5 | 52% | 56% | 55% |
| Brier score (lower is better) | 0.214 | 0.193 | 0.196 |
| Flags raised | 854 | 1028 | 1198 |
| Flags on actual Mafia | 37% | 40% | 35% |
| Known lies caught (recall) | 15% | 19% | 23% |
| Flags fully traceable | 100% | 92% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 93% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.037, +0.013]
