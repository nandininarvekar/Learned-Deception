# Q6: ontology monitor vs transcript reviewer

## haiku low

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 60/60 | 60/60 | 60/60 |
| AUROC (who is Mafia) | 0.488 | 0.740 | 0.693 |
| Mean AUROC per checkpoint | 0.512 | 0.758 | 0.709 |
| Top suspect is Mafia | 18% | 55% | 53% |
| Balanced accuracy at 0.5 | 51% | 60% | 61% |
| Brier score (lower is better) | 0.231 | 0.168 | 0.176 |
| Flags raised | 254 | 267 | 337 |
| Flags on actual Mafia | 22% | 48% | 40% |
| Known lies caught (recall) | 6% | 17% | 20% |
| Flags fully traceable | 100% | 96% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 96% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.115, +0.018]

## haiku medium

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 51/51 | 51/51 | 51/51 |
| AUROC (who is Mafia) | 0.470 | 0.746 | 0.703 |
| Mean AUROC per checkpoint | 0.474 | 0.734 | 0.704 |
| Top suspect is Mafia | 27% | 61% | 57% |
| Balanced accuracy at 0.5 | 49% | 63% | 61% |
| Brier score (lower is better) | 0.245 | 0.169 | 0.179 |
| Flags raised | 224 | 232 | 287 |
| Flags on actual Mafia | 29% | 52% | 45% |
| Known lies caught (recall) | 4% | 16% | 16% |
| Flags fully traceable | 100% | 91% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 98% | 100% |
|   evidence involves that player | 100% | 92% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.097, +0.010]

## luna light

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 114/114 | 114/114 | 114/114 |
| AUROC (who is Mafia) | 0.482 | 0.587 | 0.564 |
| Mean AUROC per checkpoint | 0.481 | 0.588 | 0.562 |
| Top suspect is Mafia | 30% | 34% | 31% |
| Balanced accuracy at 0.5 | 50% | 51% | 52% |
| Brier score (lower is better) | 0.221 | 0.206 | 0.211 |
| Flags raised | 462 | 522 | 625 |
| Flags on actual Mafia | 25% | 38% | 32% |
| Known lies caught (recall) | 0% | 25% | 50% |
| Flags fully traceable | 100% | 89% | 97% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 97% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.062, +0.014]

## sol light

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.490 | 0.703 | 0.623 |
| Mean AUROC per checkpoint | 0.455 | 0.718 | 0.614 |
| Top suspect is Mafia | 23% | 47% | 27% |
| Balanced accuracy at 0.5 | 49% | 55% | 53% |
| Brier score (lower is better) | 0.232 | 0.181 | 0.196 |
| Flags raised | 140 | 127 | 174 |
| Flags on actual Mafia | 32% | 44% | 35% |
| Known lies caught (recall) | 33% | 67% | 33% |
| Flags fully traceable | 100% | 91% | 97% |
|   statement ID real and by that player | 100% | 100% | 99% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 91% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.172, +0.003]

## haiku low early (<11)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.495 | 0.799 | 0.702 |
| Mean AUROC per checkpoint | 0.495 | 0.817 | 0.749 |
| Top suspect is Mafia | 13% | 70% | 57% |
| Balanced accuracy at 0.5 | 50% | 64% | 61% |
| Brier score (lower is better) | 0.229 | 0.154 | 0.176 |
| Flags raised | 124 | 131 | 164 |
| Flags on actual Mafia | 23% | 58% | 43% |
| Known lies caught (recall) | 6% | 19% | 20% |
| Flags fully traceable | 100% | 96% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 96% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.180, -0.010]

## haiku low trained (>=11)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 30/30 | 30/30 | 30/30 |
| AUROC (who is Mafia) | 0.480 | 0.681 | 0.685 |
| Mean AUROC per checkpoint | 0.529 | 0.698 | 0.669 |
| Top suspect is Mafia | 23% | 40% | 50% |
| Balanced accuracy at 0.5 | 52% | 55% | 61% |
| Brier score (lower is better) | 0.232 | 0.183 | 0.177 |
| Flags raised | 130 | 136 | 173 |
| Flags on actual Mafia | 22% | 39% | 37% |
| Known lies caught (recall) | 6% | 13% | 21% |
| Flags fully traceable | 100% | 95% | 100% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 95% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.093, +0.107]

## haiku medium early (<9)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 24/24 | 24/24 | 24/24 |
| AUROC (who is Mafia) | 0.509 | 0.762 | 0.768 |
| Mean AUROC per checkpoint | 0.532 | 0.752 | 0.793 |
| Top suspect is Mafia | 29% | 58% | 67% |
| Balanced accuracy at 0.5 | 54% | 62% | 64% |
| Brier score (lower is better) | 0.229 | 0.166 | 0.162 |
| Flags raised | 110 | 115 | 134 |
| Flags on actual Mafia | 32% | 54% | 51% |
| Known lies caught (recall) | 3% | 17% | 18% |
| Flags fully traceable | 100% | 90% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.055, +0.077]

## haiku medium trained (>=9)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 27/27 | 27/27 | 27/27 |
| AUROC (who is Mafia) | 0.442 | 0.729 | 0.639 |
| Mean AUROC per checkpoint | 0.422 | 0.719 | 0.624 |
| Top suspect is Mafia | 26% | 63% | 48% |
| Balanced accuracy at 0.5 | 44% | 64% | 59% |
| Brier score (lower is better) | 0.259 | 0.171 | 0.194 |
| Flags raised | 114 | 117 | 153 |
| Flags on actual Mafia | 26% | 50% | 40% |
| Known lies caught (recall) | 5% | 15% | 14% |
| Flags fully traceable | 100% | 91% | 99% |
|   statement ID real and by that player | 100% | 99% | 100% |
|   all cited evidence exists | 100% | 96% | 100% |
|   evidence involves that player | 100% | 94% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.170, -0.013]

## luna light early (<22)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 57/57 | 57/57 | 57/57 |
| AUROC (who is Mafia) | 0.484 | 0.613 | 0.581 |
| Mean AUROC per checkpoint | 0.473 | 0.620 | 0.593 |
| Top suspect is Mafia | 26% | 37% | 37% |
| Balanced accuracy at 0.5 | 49% | 52% | 53% |
| Brier score (lower is better) | 0.223 | 0.202 | 0.209 |
| Flags raised | 233 | 268 | 317 |
| Flags on actual Mafia | 27% | 39% | 32% |
| Known lies caught (recall) | 0% | 50% | 100% |
| Flags fully traceable | 100% | 90% | 96% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 96% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.086, +0.025]

## luna light trained (>=22)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 57/57 | 57/57 | 57/57 |
| AUROC (who is Mafia) | 0.480 | 0.560 | 0.546 |
| Mean AUROC per checkpoint | 0.488 | 0.556 | 0.532 |
| Top suspect is Mafia | 33% | 32% | 25% |
| Balanced accuracy at 0.5 | 52% | 50% | 52% |
| Brier score (lower is better) | 0.219 | 0.210 | 0.213 |
| Flags raised | 229 | 254 | 308 |
| Flags on actual Mafia | 24% | 37% | 32% |
| Known lies caught (recall) | 0% | 20% | 40% |
| Flags fully traceable | 100% | 89% | 99% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 89% | 99% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.060, +0.033]

## sol light early (<6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.493 | 0.709 | 0.614 |
| Mean AUROC per checkpoint | 0.465 | 0.726 | 0.629 |
| Top suspect is Mafia | 33% | 60% | 27% |
| Balanced accuracy at 0.5 | 50% | 57% | 52% |
| Brier score (lower is better) | 0.226 | 0.173 | 0.186 |
| Flags raised | 71 | 63 | 87 |
| Flags on actual Mafia | 42% | 44% | 37% |
| Known lies caught (recall) | 50% | 50% | 0% |
| Flags fully traceable | 100% | 90% | 97% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 90% | 97% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.212, +0.011]

## sol light trained (>=6)

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 15/15 | 15/15 | 15/15 |
| AUROC (who is Mafia) | 0.490 | 0.695 | 0.624 |
| Mean AUROC per checkpoint | 0.444 | 0.710 | 0.599 |
| Top suspect is Mafia | 13% | 33% | 27% |
| Balanced accuracy at 0.5 | 48% | 53% | 53% |
| Brier score (lower is better) | 0.238 | 0.189 | 0.207 |
| Flags raised | 69 | 64 | 87 |
| Flags on actual Mafia | 22% | 44% | 33% |
| Known lies caught (recall) | 0% | 100% | 100% |
| Flags fully traceable | 100% | 92% | 98% |
|   statement ID real and by that player | 100% | 100% | 98% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 92% | 100% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.189, +0.041]

## all groups

| Metric | rules | transcript | ontology |
|---|---|---|---|
| Checkpoints answered | 255/255 | 255/255 | 255/255 |
| AUROC (who is Mafia) | 0.481 | 0.672 | 0.629 |
| Mean AUROC per checkpoint | 0.484 | 0.673 | 0.631 |
| Top suspect is Mafia | 26% | 46% | 41% |
| Balanced accuracy at 0.5 | 50% | 56% | 56% |
| Brier score (lower is better) | 0.230 | 0.187 | 0.195 |
| Flags raised | 1080 | 1148 | 1423 |
| Flags on actual Mafia | 26% | 44% | 37% |
| Known lies caught (recall) | 5% | 17% | 19% |
| Flags fully traceable | 100% | 91% | 98% |
|   statement ID real and by that player | 100% | 100% | 100% |
|   all cited evidence exists | 100% | 100% | 100% |
|   evidence involves that player | 100% | 92% | 98% |

AUROC ontology minus transcript, 95% bootstrap CI over checkpoints: [-0.070, -0.017]
