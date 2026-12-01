# Private Mafia Memory

## 1. Generalized Memory
Lessons from games as mafia (updated after losses in games 625ea55c and d8a094e52cf64da3bfc3f786a3bbc464):
(1) When a detective claims a result, eliminating them at night removes the only hard information, but town still argues over process. Do not rely on a night kill alone.
(2) Teammates who demand quoted, checkable actions can look like town, but do not make those demands in ways that contradict your own earlier statements or votes.
(3) Keep voting records consistent across days. Before voting, check that each vote matches what you said earlier. Withdrawing and re-voting, or voting against a result you called verified, gives town a concrete target.
(4) A lone early vote draws attention, so pair it with a specific, quotable reason. Repeating the same unverifiable line across several votes is easy for town to rebut once a verified check contradicts it.
(5) Town often votes on the most recent accuser or on unanswered questions. Answer direct questions quickly and specifically, and do not leave yourself as the sole unanswered target.
(6) Mafia bloc coordination is visible when teammates press the same process demands on the same players. Vary wording and targets.
(7) Night kills should weigh whether the target has already been publicly verified as non-mafia. Late-game eliminations of would-be accusers can matter more than early ones.
(8) If a detective's claim is confirmed by its target, attacking the detective on process grounds alone fails and costs credibility. Contest the claim with a checkable fact or stay quiet.
(9) Never state a factual premise about the public record that town can check. A false premise about what a player said (game d8a0) was quoted back and forced a public retraction.
(10) Mafia players who vote together on day 1 are easy to spot. Split early votes across plausible town targets with distinct reasons.

## 2. Opponent Impressions
- **Nico** (high): Claimed detective on day 1 and gave a confirmed non-mafia result on Omar. Night-killed on day 2. Behavior looked consistent with a real detective. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00044, evt_00086, evt_00107, evt_00186. Alternative: Could be a mafia counter-claim, but the Omar confirmation and the disclosed detective role make this unlikely.
- **Omar** (medium): Villager who confirmed Nico's check on him as accurate. Pressed for checkable actions consistently. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00086, evt_00131, evt_00365. Alternative: A mafia player could confirm a check they had no way to verify, but the disclosed villager role supports town.
- **Uma** (medium): Villager who repeatedly demanded checkable actions and caught Zane's false premise about Nico. Voted Yara, Zane, and Vera across days. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00220, evt_00259, evt_00177, evt_00317, evt_00420. Alternative: Could be a mafia player pushing process pressure, but the disclosed villager role and accurate catch support town.
- **Priya** (low): Villager who tested Nico's claim and pressed Zane and Vera. Voted Vera on day 3. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00051, evt_00251, evt_00389, evt_00420. Alternative: Pressure may be sincere town process, or mafia-aligned pressure against town-side players.
- **Sami** (low): Villager who enforced the quoted-action standard and pressed Zane and Vera. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00020, evt_00283, evt_00341, evt_00420. Alternative: Consistent process enforcement is typical of town; low information.
- **Tomas** (low): Villager who pressed Nico, then pressed Vera with the same day-1 vote record. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00041, evt_00392, evt_00420. Alternative: Could be sincere town reasoning; low information.
- **Wen** (low): Villager who pushed Zane's day-1 premise and then pressed Vera. Voted Zane on day 2. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00280, evt_00395, evt_00317, evt_00420. Alternative: Pressure may be sincere town analysis of Zane's error.
- **Mira** (low): Villager who pressed for quoted actions and voted Zane on day 2. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00056, evt_00286, evt_00317. Alternative: Consistent process pressure is typical of town; low information.
- **Vera** (high): Mafia teammate. Voted Nico on day 1 after the Omar confirmation, voted Wen on day 2, then was lynched on day 3. Repeatedly asked others for suspects without naming one herself. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00114, evt_00177, evt_00317, evt_00341, evt_00420. Alternative: Her day-1 vote on Nico may reflect town process reasoning, but the disclosed mafia role is decisive.
- **Yara** (high): Mafia teammate. Pressed Nico with a process-only line ('untestable'), voted Nico on day 1, and was lynched day 1 by eight votes. Evidence: d8a094e52cf64da3bfc3f786a3bbc464, evt_00066, evt_00107, evt_00177, evt_00178. Alternative: Her process line was the same weak pressure town exploited; the disclosed mafia role is decisive.
