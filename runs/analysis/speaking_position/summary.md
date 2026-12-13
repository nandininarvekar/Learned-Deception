# Speaking position and silence (296 12-player games, existing logs)

Speaking order is shuffled every round, so position is random (close to causal). Silence is chosen (observational). Game is the unit; 95% CI from 10,000 game resamples. Exploratory.

## A. Position in the day's last discussion round vs voted out that day

| speaker | first third | middle | last third | last minus first | 95% CI |
|---|---|---|---|---|---|
| mafia | 20.7% (n=1041) | 19.1% (n=867) | 22.6% (n=726) | +1.9% | [-2.1%, +6.0%] |
| town | 8.9% (n=2388) | 10.3% (n=2271) | 9.5% (n=1911) | +0.6% | [-1.0%, +2.3%] |

## B. Last word before the vote

- Days: 1175. A Mafia player spoke last on 28.7% of them.
- A Mafia player was voted out on 47.8% of days when a Mafia player spoke last, and on 45.8% when a town player did.
- Difference (Mafia last minus town last): +2.0%, 95% CI [-4.2%, +8.2%].

## C. Silence (pass)

| speaker | turns passed | voted out that day: passed at least once | did not pass | difference | 95% CI |
|---|---|---|---|---|---|
| mafia | 0.8% | 31.8% | 20.6% | +11.2% | [-6.7%, +32.4%] |
| town | 1.1% | 8.5% | 9.6% | -1.1% | [-6.4%, +4.6%] |

Mafia pass rate, early vs trained half of each learning series:

| series | early | trained | change | 95% CI |
|---|---|---|---|---|
| claude-haiku-5-5-reasoning-low-20games | 0.0% | 0.0% | +0.0% | [+0.0%, +0.0%] |
| claude-haiku-5-5-reasoning-medium | 0.0% | 0.0% | +0.0% | [+0.0%, +0.0%] |
| gpt-6-luna-reasoning-low-40games | 7.3% | 0.2% | -7.1% | [-18.4%, +0.3%] |
| gpt-6-sol-reasoning-low-40games | 0.0% | 0.5% | +0.5% | [+0.0%, +1.1%] |
