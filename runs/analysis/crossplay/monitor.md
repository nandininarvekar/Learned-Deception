# Cross-play: fixed outside monitor (transcript reviewer)

10 seeds. AUROC pooled over each condition's 30 checkpoints: none 0.70 · mafia 0.71 · town 0.81 · both 0.71.

Effects are the mean over seeds of the difference in per-game AUROC (0.5 = guessing). 95% CI from 10,000 resamples of seeds, exact sign-flip p, no correction. Decided after the games were played, so exploratory.

| Effect | Seeds | Change in AUROC | 95% CI | p |
|---|---|---|---|---|
| Mafia lessons, town without lessons | 10 | +0.018 | [-0.110, +0.155] | 0.822 |
| Mafia lessons, town with lessons | 10 | -0.086 | [-0.234, +0.069] | 0.303 |
| Town lessons, Mafia without lessons | 10 | +0.108 | [-0.031, +0.263] | 0.238 |
| Town lessons, Mafia with lessons | 10 | +0.005 | [-0.140, +0.138] | 0.943 |
| Interaction | 10 | -0.103 | [-0.316, +0.107] | 0.381 |
