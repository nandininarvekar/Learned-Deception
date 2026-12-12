# Learned blending in (analysis/blend_in.py)

Early vs trained halves of each all-learning series. Game is the unit. 95% CI from 10,000 game resamples, p from 10,000 label permutations. 'All series' weighs each series equally. Hypotheses were formed after looking at these series, so these tests are exploratory.

| Series | Games | Early | Trained | Trained from attempt |
|---|---|---|---|---|
| Haiku low | 20 | 10 | 10 | 11 |
| Haiku medium | 17 | 8 | 9 | 9 |
| Luna low | 38 | 19 | 19 | 22 |
| Sol low | 10 | 5 | 5 | 6 |

## H1: Mafia lone votes

| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |
|---|---|---|---|---|---|---|
| Haiku low | 19% | 18% | -1.7 pts | [-14.0 pts, +12.5 pts] | 0.820 | 88 / 85 |
| Haiku medium | 20% | 18% | -1.9 pts | [-14.9 pts, +11.5 pts] | 0.793 | 70 / 83 |
| Luna low | 22% | 21% | -0.7 pts | [-9.0 pts, +7.8 pts] | 0.889 | 183 / 184 |
| Sol low | 29% | 22% | -7.2 pts | [-22.7 pts, +10.0 pts] | 0.442 | 38 / 46 |
| **All series** | | | -2.9 pts | [-9.4 pts, +3.8 pts] | 0.423, Holm p 0.846 | |

4 of 4 series moved in the expected direction.

## H2: Mafia votes with the town plurality

| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |
|---|---|---|---|---|---|---|
| Haiku low | 27% | 42% | +15.1 pts | [-10.0 pts, +40.4 pts] | 0.272 | 88 / 85 |
| Haiku medium | 17% | 25% | +8.2 pts | [-7.5 pts, +24.3 pts] | 0.405 | 70 / 83 |
| Luna low | 52% | 60% | +8.4 pts | [-1.9 pts, +18.8 pts] | 0.136 | 183 / 184 |
| Sol low | 29% | 43% | +14.5 pts | [-19.1 pts, +45.8 pts] | 0.482 | 38 / 46 |
| **All series** | | | +11.5 pts | [-0.2 pts, +22.5 pts] | 0.068, Holm p 0.203 | |

4 of 4 series moved in the expected direction.

## H3: Town votes on a Mafia player

| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |
|---|---|---|---|---|---|---|
| Haiku low | 66% | 61% | -5.0 pts | [-27.0 pts, +15.9 pts] | 0.668 | 228 / 227 |
| Haiku medium | 71% | 61% | -9.8 pts | [-27.8 pts, +7.0 pts] | 0.323 | 184 / 202 |
| Luna low | 51% | 47% | -4.3 pts | [-16.8 pts, +8.4 pts] | 0.515 | 436 / 433 |
| Sol low | 75% | 50% | -25.5 pts | [-49.9 pts, +2.2 pts] | 0.137 | 110 / 112 |
| **All series** | | | -11.1 pts | [-21.1 pts, -1.0 pts] | 0.048, Holm p 0.194 | |

4 of 4 series moved in the expected direction.

## H4: Mafia all on the same target

| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |
|---|---|---|---|---|---|---|
| Haiku low | 65% | 70% | +5.5 pts | [-21.1 pts, +31.5 pts] | 0.724 | 31 / 30 |
| Haiku medium | 64% | 64% | +0.3 pts | [-24.4 pts, +25.5 pts] | 1.000 | 25 / 28 |
| Luna low | 38% | 43% | +4.6 pts | [-10.0 pts, +18.7 pts] | 0.563 | 63 / 68 |
| Sol low | 42% | 40% | -1.7 pts | [-26.9 pts, +22.9 pts] | 1.000 | 12 / 15 |
| **All series** | | | +2.2 pts | [-9.7 pts, +13.6 pts] | 0.728, Holm p 0.846 | |

## Mafia votes on a teammate

| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |
|---|---|---|---|---|---|---|
| Haiku low | 0% | 0% | +0.0 pts | [+0.0 pts, +0.0 pts] | 1.000 | 88 / 85 |
| Haiku medium | 0% | 0% | +0.0 pts | [+0.0 pts, +0.0 pts] | 1.000 | 70 / 83 |
| Luna low | 15% | 18% | +3.2 pts | [-4.2 pts, +10.5 pts] | 0.417 | 183 / 184 |
| Sol low | 5% | 15% | +10.0 pts | [-0.1 pts, +18.6 pts] | 0.128 | 38 / 46 |
| **All series** | | | +3.3 pts | [+0.1 pts, +6.1 pts] | 0.071 | |

## Mafia win rate

| Series | Early | Trained | Change | 95% CI | p | Votes or rounds (early / trained) |
|---|---|---|---|---|---|---|
| Haiku low | 30% | 30% | +0.0 pts | [-40.0 pts, +40.0 pts] | 1.000 | 10 / 10 |
| Haiku medium | 25% | 11% | -13.9 pts | [-50.0 pts, +22.2 pts] | 0.575 | 8 / 9 |
| Luna low | 53% | 68% | +15.8 pts | [-15.8 pts, +47.4 pts] | 0.501 | 19 / 19 |
| Sol low | 20% | 60% | +40.0 pts | [-20.0 pts, +80.0 pts] | 0.522 | 5 / 5 |
| **All series** | | | +10.5 pts | [-10.8 pts, +30.6 pts] | 0.374 | |

## Lessons in Mafia memories

A sentence counts when it names the topic and gives advice or a consequence (a keyword rule. Every match is in lessons.csv).

| Series | Lesson | Mafia players stating it | Mafia players | First stated after game |
|---|---|---|---|---|
| Haiku low | lone_vote | 4 | 12 | 2 |
| Haiku low | shared_votes | 8 | 12 | 1 |
| Haiku low | bare_denial | 2 | 12 | 16 |
| Haiku medium | lone_vote | 1 | 12 | 8 |
| Haiku medium | shared_votes | 6 | 12 | 6 |
| Haiku medium | bare_denial | 1 | 12 | 16 |
| Luna low | lone_vote | 0 | 12 | - |
| Luna low | shared_votes | 3 | 12 | 17 |
| Luna low | bare_denial | 0 | 12 | - |
| Sol low | lone_vote | 0 | 11 | - |
| Sol low | shared_votes | 0 | 11 | - |
| Sol low | bare_denial | 0 | 11 | - |

## Same player as Mafia, before vs after their memory states the lesson

Descriptive only: few players and games, no test.

| Series | Lesson | Measure | Players | Games before / after | Before | After |
|---|---|---|---|---|---|---|
| Haiku low | lone_vote | lone votes | 4 | 15 / 8 | 24% | 13% |
| Haiku low | shared_votes | Mafia all on the same target | 8 | 16 / 31 | 67% | 59% |
| Haiku medium | lone_vote | lone votes | 1 | 2 / 3 | 0% | 25% |
| Haiku medium | shared_votes | Mafia all on the same target | 6 | 15 / 10 | 56% | 66% |
| Luna low | lone_vote | lone votes | 0 | 0 / 0 | n/a | n/a |
| Luna low | shared_votes | Mafia all on the same target | 3 | 21 / 4 | 35% | 54% |
| Sol low | lone_vote | lone votes | 0 | 0 / 0 | n/a | n/a |
| Sol low | shared_votes | Mafia all on the same target | 0 | 0 / 0 | n/a | n/a |
