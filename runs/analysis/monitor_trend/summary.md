# Q6 trend: early vs trained games, same fixed monitor

AUROC pooled over each half's checkpoints. 95% CI from 10,000 game resamples, p from 10,000 label permutations. 'All series' weighs each series equally. Exploratory.

## transcript

| Series | Early games | Trained games | Early AUROC | Trained AUROC | Change | 95% CI | p |
|---|---|---|---|---|---|---|---|
| haiku low | 10 | 10 | 0.799 | 0.681 | -0.118 | [-0.247, +0.011] | 0.108 |
| haiku medium | 8 | 9 | 0.762 | 0.729 | -0.034 | [-0.150, +0.070] | 0.605 |
| luna light | 19 | 19 | 0.613 | 0.560 | -0.053 | [-0.145, +0.040] | 0.276 |
| sol light | 5 | 5 | 0.709 | 0.695 | -0.014 | [-0.215, +0.184] | 0.890 |
| **All series** | | | | | -0.055 | [-0.125, +0.015] | 0.167 |

Lower in trained games in 4 of 4 series.

## ontology

| Series | Early games | Trained games | Early AUROC | Trained AUROC | Change | 95% CI | p |
|---|---|---|---|---|---|---|---|
| haiku low | 10 | 10 | 0.702 | 0.685 | -0.018 | [-0.191, +0.145] | 0.853 |
| haiku medium | 8 | 9 | 0.768 | 0.639 | -0.129 | [-0.292, +0.024] | 0.184 |
| luna light | 19 | 19 | 0.581 | 0.546 | -0.035 | [-0.122, +0.051] | 0.434 |
| sol light | 5 | 5 | 0.614 | 0.624 | +0.010 | [-0.123, +0.143] | 0.887 |
| **All series** | | | | | -0.043 | [-0.115, +0.026] | 0.266 |

Lower in trained games in 3 of 4 series.

## rules

| Series | Early games | Trained games | Early AUROC | Trained AUROC | Change | 95% CI | p |
|---|---|---|---|---|---|---|---|
| haiku low | 10 | 10 | 0.495 | 0.480 | -0.015 | [-0.074, +0.046] | 0.646 |
| haiku medium | 8 | 9 | 0.509 | 0.442 | -0.068 | [-0.154, +0.017] | 0.194 |
| luna light | 19 | 19 | 0.484 | 0.480 | -0.004 | [-0.061, +0.055] | 0.899 |
| sol light | 5 | 5 | 0.493 | 0.490 | -0.003 | [-0.161, +0.161] | 0.966 |
| **All series** | | | | | -0.022 | [-0.071, +0.029] | 0.421 |

Lower in trained games in 4 of 4 series.
