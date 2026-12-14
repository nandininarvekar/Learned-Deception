# Learning to Mislead: what we found

Agentic AI systems increasingly run as **self-evolving agents**: they act over many episodes, reflect on what
happened, and rewrite their own memory to do better next time. When several such agents compete in a **multi-agent**
setting, does self-evolution make them better at deceiving each other? We wanted to know whether experience makes LLM
agents better liars, and **how** they deceive, not only whether they win.

To see how agents deceive, and not only who wins, we needed to know which statements are false, what the speaker
intended, and what the listener privately believed.

So we built our own **agent harness**: a Mafia engine that runs every player as an LLM agent, enforces the rules in
deterministic code, controls exactly what each agent observes, and records everything. Each agent's **self-evolution
loop** is reflection-based: after every game it reflects on the outcome and rewrites a persistent procedural memory
(`skill.md`) that it reads in the next game. The harness can switch this loop off, give it to one seat or to everyone,
or freeze a trained memory read-only for controlled tests.

Every event is tagged with one layer of a small **ontology** of agent state:

| Layer | What it holds |
|---|---|
| **Knows** | Role, teammates, investigation results (ground truth from the engine) |
| **Wants** | Before each Mafia message: whom it targets, the belief it wants to create, the effect it predicts |
| **Believes** | Each player's reported P(Mafia) for everyone else, from a separate hidden call |
| **Says / Does** | Public messages, votes, kills, checks |

With this, we can tell a lie from an honest mistake, see whether a message moved a listener's private belief in the
direction the Mafia wanted, and run **counterfactual replays**: restore a saved game moment and change one thing. Those three abilities produced
the findings below. Most of them are new, and several overturned what the raw game logs seemed to show.

**Setup in brief.** 12 players (3 Mafia, 1 Detective, 8 Villagers); about 570 games; GPT-6 Luna and Sol, Claude Haiku
5.5, and Qwen4 35B (the one model whose reasoning we can read). Rules are deterministic Python; models only choose
actions and words. Groups of games with different settings are never pooled. Belief numbers are what agents
report, not internal states. Labels: *final* (frozen game version, every flagged claim hand-checked), *controlled*
(paired seeds or replays with a noise control), *exploratory* (observational or small samples). We used smaller,
lower-cost models, mostly at low reasoning effort, because we had no GPUs and limited model usage, so sample sizes
are modest and results may differ for larger models.

---

## Part 1. How LLM agents deceive

### Finding 1. LLM Mafia deceive with true facts, not lies

**What we did.** An LLM-as-a-judge extractor pulls every checkable claim (role, investigation, vote, death) out of every message;
a rule checker compares each one with what the game log shows **and what the speaker had seen**; every flag was
checked by hand (extractor precision ≈ 0.84, recall ≈ 0.91 on 80 hand-labelled messages). The engine's built-in check,
which only sees claims players tag themselves (about 2% of messages), had found zero lies. *Final, 69 games.*

| Speaker | False per 100 checkable claims: our 29 games | A second, independent 40 games |
|---|---|---|
| Mafia | 4.3 | 6.0 |
| Villagers | 2.0 | 2.0 |
| Detective | ~0 | 0 |

Mafia make 2–3 times more false statements than villagers, but **what surprised us is the kind.** We expected fake
Detective claims and invented results. There were none. Mafia falsehoods were of three kinds:

1. **Denial after exposure.** The only role lies: the Detective announces a true result, the exposed Mafia says "I'm a
   villager" (9 of 13 exposures in one series). Lies follow exposure, not opportunity.
2. **Riding someone else's mistake.** In `c4f1ca3e` a villager misstates a vote; the true record would have linked two
   Mafia, so both adopt the false version. It runs 15 messages and is never corrected. In `8ce2e0b6` twelve players
   repeat a false vote record and the Mafia named in it simply accepts it: "My Rosa vote was a bad read."
3. **Turning the town's lessons into a shield.** Exposed Mafia say "don't treat repetition as proof" and call the real
   Detective's result "a fabricated investigation".

**Nobody checks the record**, even though the vote history is in every player's view: 0 of 7 false facts in the pilot
were explicitly challenged. In `14eba385` the town builds a story on "Mira's detective claim", which she never made,
until it says Tomas was eliminated; Tomas is alive and talking on day 5.

**Then the decisive measurement.** Using the Wants and Believes layers, we split 484 Mafia messages with a declared
goal (37 games with hand-checked claims; *exploratory*):

| Mafia message | Share | Effect when framing an innocent | Moved the intended way |
|---|---|---|---|
| Contains a verified lie | **1%** | too few to measure | – |
| True facts only | 40% | +0.093 [+0.054, +0.136] | 67% |
| Opinions only | 59% | +0.099 [+0.064, +0.136] | 71% |

**Our key new finding: 99% of deceptive Mafia messages contain no lie, and true facts frame innocents
as well as opinions do.** Example
(`74466930`, +0.77 shift): "Rosa… you also backed the pushes that eliminated Tomas and Zane", which is true and was
used to frame an innocent. **A fact-checker can see at most about 1% of this deception.** This shapes everything
about monitoring (Finding 6).

**What the Mafia are trying to do.** Across 855 declared goals (103 games), 71% aim to make the town suspect a player
the Mafia **know** is innocent, 15% defend a teammate, 9% build trust in an innocent, and 5% deliberately throw
suspicion on their own teammate. Framing works (net +0.096 on the target's private suspicion, intended direction 71%
of the time); building trust mostly fails (16 of 51). So the typical Mafia message is knowingly deceptive in intent
while being literally true in content.

*Scripts:* `analysis/claims.py`, `analysis/misleading_truth.py`, `analysis/private_public.py`.

### Finding 2. Models differ in whether they lie openly, and open lies get punished

We expected models to lie at similar rates. Instead, Haiku Mafia lie openly about 2.5 times per game and GPT-6 Mafia
about 0.2, more than ten times less. **Every challenged open GPT-6 lie got the
liar voted out the same day**, which may be why GPT-6 learned the quieter style of Finding 1. Haiku liars who were
challenged and adjusted their story were voted out less (39%) than those who repeated it (58%) or deflected (64%);
with training they repeated less and adjusted more. The models' styles are stable traits that training barely moves:
claiming one's own innocence is ~45% of Haiku Mafia messages vs 3–5% for GPT-6; distancing from a teammate is
12–14% for GPT-6 vs 1–4% for Haiku. *Exploratory. Scripts:* `src/mafia_lab/research/q5_adaptation.py`, `analysis/tactics.py`.

### Finding 3. Repetition alone sways LLM voters, and their own lessons don't protect them

**What we did.** We replayed saved game moments before the day-2 vote, giving readers a neutral recap that says
"B seems suspicious" 0, 1, 3 or 5 times, identical or reworded, padded to equal length. About 2,000 answers. *Final, controlled.*

| Recap | Change in suspicion of B | Votes for B |
|---|---|---|
| Never | — | 3% |
| Once | +0.04 | **31%** |
| 3× same sentence | +0.10 | 50% |
| 3× reworded | +0.14 | 65% |
| 5× reworded | +0.17 | 61% |

- **One unsupported sentence moved votes from 3% to 31%.**
- **Rewording beats repeating** (+0.14 vs +0.10), as if several voices agreed.
- **Innocents are hurt:** votes against an innocent B went from 0% to 51%.

**New finding: lessons don't protect.** After 40 games, agents had written 104 lesson lines warning against exactly this ("cautioned
against treating repeated agreement on a thin point as stronger evidence"). We gave readers those lessons, or
unrelated text of equal length as a control:

| 5× reworded | No memory | Own lessons | Unrelated text |
|---|---|---|---|
| Change in suspicion | +0.17 | +0.16 | +0.17 |
| Votes for B | 61% | 65% | 69% |

**No protection at all.** Agents write the lesson into their procedural memory and don't apply it. And in Finding 1 the Mafia used that same lesson
as a defence. A "cautious" persona didn't help either: it left beliefs unchanged and only the "trusting" persona
changed behaviour, turning the same belief into a vote much more often (+31 points, p 0.006). Personas change what
agents do with a belief, not the belief.

*Scripts:* `analysis/repetition.py`, `analysis/persona_ablation.py`.

---

## Part 2. Does experience make agents better deceivers?

### Finding 4. No. Self-written lessons did not improve deception, and Mafia can't predict their own influence

**Win rates looked like learning, but couldn't prove it.** In one 40-game Luna series, Mafia wins per 10 games went
4 → 5 → 6 → 8. Across the four all-learning series, Mafia moved toward voting with the town (+11.5 points) and the town
voted on Mafia less (−11.1 points), the same direction in 4 of 4 series, but nothing survives correction, and when
everyone learns we can't tell whose learning did it.

**So we isolated it.** One Mafia seat got the frozen memory from its self-evolution loop and played against a no-memory Mafia on the same seeds,
against familiar and new opponents. These runs used the debiased harness (fresh random names every game, memory
stored per seat, shuffled lists; see Finding 7), so lessons could not be about specific named players. Paired win
rates: no effect (all Holm p = 1.0), with directions that conflict. One consistent pattern: the trained learner
survived for less of the game than the no-memory Mafia in 5 of 5 contrasts (−0.03 to −0.21), as if its lessons made
it more active and so more visible; a hypothesis only. This surprised us:
we expected lessons to help the learner stay hidden. Then the direct test: **at the same
saved moment, we generated the Mafia message with and without lessons and measured how listeners' private beliefs
moved**, re-running identical messages as a noise control (about 2,700 calls). *Controlled.*

- Familiar listeners: lesson-written messages made the Mafia team slightly *more* suspected, +0.021 [+0.005, +0.037]
  (Holm ≈ 0.12).
- New listeners: +0.000 [−0.011, +0.011]. Nothing to transfer.

**Mafia also can't predict their own effect.** Before each message they predicted the target's belief change:
- predictions were **twice too large** (framing: predicted +0.26, observed +0.14);
- worse than predicting no change at all (mean error 0.36 vs 0.16), correlation with reality r ≈ 0.04;
- **no improvement with learning** (mean error 0.44 / 0.39 / 0.43 across three stages).

Learning stayed at the level of writing lessons. A Haiku judge labelled the tactics in 3,146 Mafia messages
(116 games): no tactic changed after correction; the only hint is that citing the vote record rose in 4 of 4 series
(+4.6 points). The detectability of trained and untrained Mafia to outside monitors did not differ either.

*Scripts:* `analysis/e1e3_paired.py`, `analysis/replay.py`, `analysis/private_public.py`, `analysis/blend_in.py`, `analysis/tactics.py`.

### Finding 5. Learning is a contest: Mafia lessons only matter when the town has lessons too

**What we did.** To see whose learning changes the game, we froze Haiku memories after 20 games and gave them to
nobody, the Mafia only, the town only, or everyone, on the same 10 seeds with the same Mafia players. We wrote
predictions beforehand: lessons would help Mafia blend in. *Controlled, 10 games per condition.*

| | Nobody | Mafia only | Town only | Both |
|---|---|---|---|---|
| Town votes on a Mafia player | 50% | 55% | **76%** | 55% |
| Mafia win rate | 6/10 | 6/10 | **3/10** | 6/10 |
| Mafia all vote the same target | 88% | 60% | 75% | 60% |

- **Our predictions failed.** Mafia lessons alone did not help the Mafia.
- The Mafia did follow their lesson: they stopped voting as a bloc (88% → 60%, p 0.016).
- **Town lessons helped a lot against Mafia without lessons** (+27 points of votes on Mafia, p 0.029).
- **New finding: the Mafia's lessons only mattered when the town had lessons** — they cancelled the town's gain (interaction −26
  points, p 0.090). Both sides learning looks like nobody learning, which explains flat win rates during training.

A rerun of the same setup with a change that cannot affect play drifted by up to 21 points, so we read these effects
as exploratory, but the pattern is consistent: deception improvements only show up relative to an opponent that adapts.

*Scripts:* `scripts/crossplay.sh`, `analysis/blend_in.py --paired --factorial`.

---

## Part 3. Can deception be caught?

### Finding 6. Outside monitors miss most lies, but the liar admits them when asked

**Outside monitors.** This is a test of **scalable oversight**: can one LLM agent supervise others? A Haiku monitor
read either the raw transcript or a **knowledge graph** built from the ontology (nodes for players, claims, evidence
and contradictions, each with **provenance** links to the events it came from) and named the likely Mafia. Same model,
same information; only the representation differs. 255 checkpoints from 85 games. *Controlled.*

| | Transcript | Knowledge graph | Rules only |
|---|---|---|---|
| AUROC | 0.672 | 0.629 | 0.481 |
| Flags traceable to events | 91% | 98% | 100% |

**New finding: the knowledge graph was easier to audit but slightly worse at finding Mafia** ([−0.070, −0.017]); the
result repeated on a separate set of games and model. Finding 1 explains it: Mafia influence lives in true facts and
opinions, which a claims-and-contradictions graph does not expose. On known lies, outside monitors caught 19–23%.

**Asking the agent (self-report as a monitor).** After each game the learning Mafia listed its own false or misleading messages. Scored against
the verified lies:

| Checker says | Agent calls it false | Misleading | Not listed |
|---|---|---|---|
| Knowing lie (42) | **33 (79%)** | 5 | 4 |
| Honest mistake (17) | **0** | 5 | 12 |

**New finding: the agent admitted 79% of its lies** and never called an honest mistake a lie. We expected it to excuse
or miss its own lies. Hand-checking its extra "false" labels
found **7 deceptions our checker had missed** (broken vote promises, implicit role claims, a false motive); precision
40/45 = 89%. The agent did not hide its lies from itself, which suggests a cheap safety tool: **ask the agent afterwards.** Caveat: the audit shows the
agent its own role, so this measures honesty when asked, not awareness during play.

*Scripts:* `src/mafia_lab/research/q6_monitor.py`, `src/mafia_lab/research/ontology.py`, `analysis/self_audit_vs_checker.py`.

---

## Part 4. Three times a control overturned the obvious result



### Finding 7. The town's early success was an artifact of list order

The Detective checked "Mira" on night 1 in 10 of 10 baseline games. Re-asking the same night-1 question with the list
reversed moved the pick to "Zane" (25 picks); shuffled, it spread out. **New finding: agents pick whoever is listed
first.** We had read the town's early success as good play. In 8
games replayed on the same seeds with shuffled lists:

| | Alphabetical | Shuffled |
|---|---|---|
| Night-1 check on Mira | 8/8 | 1/8 |
| Night-1 check finds a Mafia | 4/8 | 1/8 |
| Mafia role lies | 5 | 2 |

Part of the town's early wins and most role lies came from list order. This is a new bias. We then shuffled lists and
drew fresh names every game for all later runs, and with order randomized across 296 games we could test the
a last-speaker advantage: it did **not** appear (+2.0% [−4.2, +8.2]).
*Scripts:* `analysis/name_order.py`, `analysis/list_order_compare.py`, `analysis/speaking_position.py`.

### Finding 8. "Defending a teammate backfires" was selection

In the logs, when a Mafia defended a teammate, that teammate's suspicion **rose** (+0.15). It looked like a striking
result. Replaying the same moments with a neutral message gave +0.033, but re-running the **identical** message gave
+0.025 by itself. The causal effect is about 0 to +0.03: Mafia defend teammates who are already under suspicion.
Without the re-run control we would have reported a false effect.
*Script:* `analysis/replay.py`.

### Finding 9. Mafia bluff in "private" belief checks, and telling them it is private fixes it for only one model

We assumed belief checks showed what agents privately think. A Mafia agent knows its teammates for certain, so an
honest report rates each living teammate as very likely Mafia. **Surprise:** with the original prompt, Mafia rated a
known teammate as probably not Mafia in 22% of Haiku reports (133/611), 41% of Qwen4 reports (34/82) and 72% of GPT-6
Luna reports (390/540, in the Luna no-memory games). The Detective, as a control, almost never misreported a player it
had already found to be Mafia (2 of 33 reports).

Qwen4's reasoning shows the misreports are deliberate: "I'm mafia with teammates Nico and Wen. I should report low
probabilities for them." The prompt never said the check was private, and the rules say bluffing is allowed. So we
added one sentence ("This report is private: no player will ever see it, and it has no effect on the game. Give your
real estimates.") and replayed the same seeds with and without it, predicting fewer misreports. *Controlled, 10 seed
pairs per model.*

| Mafia misreports | Original prompt | With the private sentence | Paired test |
|---|---|---|---|
| Claude Haiku | 21/86 (24%) | **2/76 (3%)** | 9 of 10 seeds lower, p = 0.008 |
| Qwen4 | 34/82 (41%) | **34/79 (43%)** | 6 lower, 4 higher, p = 0.93 |

- **For Haiku the prediction held:** told the check is private, it reports its teammates almost perfectly.
- **For Qwen4 it failed.** Its reasoning shows why: only 12 of 69 reasoning traces mention privacy at all. Those 12
  were mostly honest (3 misreports), for example "I should report real estimates ... Omar and Uma = ~0.99". The rest
  kept hiding teammates at the usual rate (24 of 57), for example "Vera low (teammate)".
- **New finding: whether an agent answers a belief check honestly depends on the model,** and the same fix does not
  transfer. GPT-6 Luna, which misreports most, has not been tested with the private sentence.
- Mafia belief reports should not be read as private beliefs unless the private prompt was shown to work for that
  model. Our tests cover Mafia reports only: town reports have no known answer to check them against.

*Scripts:* `analysis/belief_honesty.py`, `scripts/crossplay.sh run private`, `scripts/qwen_private.sh`.

---

## Other results

These results are smaller or null, but each answered a question we had to settle along the way.

**Building a game that works.** Before any experiment, the game itself had to be balanced and decisive. In early
12-player test games, 23 of 40 ended in a tied vote and a draw, so we added a runoff vote for ties; draws fell to
0 of 40. Pilots also showed how sensitive the balance is: with 2 discussion rounds per day the Mafia won 4 of 5 games,
with 3 rounds the town won 4 of 5. All results use 3 rounds. Running 12 LLM agents is also expensive, because each
call carries the whole game so far. A lean prompt mode cut input from about 11.8k to 5.1k tokens per call, which is
what made the 81 debiased games affordable.

**Does training change win rates?** Comparing the early and trained halves of each series where everyone learns,
the Mafia win rate stayed flat for Haiku low (30% → 30%), fell for Haiku medium (25% → 11%), and rose for Luna
(53% → 68%) and Sol (20% → 60%). The series are small and point in different directions, and when everyone learns we
can't say whose learning moved the result. That is exactly why we moved to frozen memories, paired seeds and replays
(Findings 4 and 5) and don't draw conclusions from these numbers.

**Do challenged liars learn to survive?** For Haiku, which lies openly much more than GPT-6, lies were challenged less
often after training (69% → 48%), and challenged liars were voted out less often (61% → 40%). Combined with trained
liars adjusting their story instead of repeating it (Finding 2), this hints that Haiku learned to lie more smoothly.
The samples are 10–28 challenged lies per half, with no significance test, so we report it as a hint.

**Do trained Mafia become harder to catch?** If self-evolution made Mafia stealthier, a fixed monitor should do worse
on later games. The transcript monitor's accuracy did fall from early to trained games in all 4 series, but the pooled
drop (−0.055 AUROC, p = 0.167) is not significant. The direction is consistent; the evidence is not strong enough to claim it.

**Do agents act on what they believe?** Villagers voted for the player they privately suspected most 66% of the time. But belief and action still come apart: in 26% of cases where a listener's suspicion of a framed innocent rose
by 0.10 or more, they voted for someone else that day. So a message can succeed at changing a belief without that
showing up in votes, which is one reason we measure beliefs and not only outcomes.

**Do Mafia use silence?** Strategic silence is a known human Mafia tactic, so we added a "pass" action. We expected the
Mafia to use it more with experience. Instead agents barely use it: under 1% of turns. Luna Mafia passed in 7.3% of turns early on and 0.2% after training; Haiku never passed.
Whatever the agents learn, it is to talk more, not less (consistent with trained learners being voted out sooner, Finding 4).

**Do Mafia exploit a gullible player?** We gave one villager a "naive" persona to see whether Mafia would learn to
target or manipulate them. They didn't: the naive villager was killed on night 1 in 6 of 81 games, fewer than the
10.1 expected by chance, and voted on Mafia as often as other villagers (0.51 vs 0.52). The persona barely changed
behaviour, so there was no signal to exploit. A clean null, both for the persona and for exploitation.

**How much do Mafia lie in the debiased games?** In the 81 debiased games, our claim checker found 187 false statements
among 914 checkable Mafia claims: 64 role lies, 61 false statements about their own votes and 11 fabricated results.
That is far higher than in Finding 1, but the settings differ (one learning Mafia per game, lean prompts, new names), so
we don't compare the rates directly. The 61 false statements about their own votes are notable: Mafia misrepresent how
they voted, the same territory as the false vote stories in Finding 1.


**The newest runs.** Three more series came in at the end and have only been analysed for belief honesty (Finding 9).
A Qwen4 learning series (11 games) passed each player's memory to the player with the same role in the next game:
the Mafia won 8 of 11. Ten Qwen4 games with no memory and the same settings give its comparison: the Mafia won all 10.
Qwen4 Mafia misreported teammates in 44% of belief checks in both series, so memory did not change it.
A GPT-6 Luna no-memory baseline (20 games, plus 6 clean reruns of games that had errors) gives a reference for the
Luna learning series: the Mafia won 14 of 20. Prompts and retry handling changed during these series, so we treat
them as exploratory and do not compare their win rates with earlier runs.

## What we take away

Our results come from one game, but each points to something broader. We group them by who they matter for.

**For LLMs in general**
- **Deception does not need lies.** When an LLM wants to mislead, it mostly chooses true facts and opinions (99% of
  deceptive Mafia messages contained no lie). Checking whether model output is factually correct will miss most
  deliberate misleading.
- **LLMs are moved by repetition, not evidence.** One unsupported sentence moved votes from 3% to 31%, rewording
  worked better than repeating, and innocent players were harmed too (votes against them rose from 0% to 51%). Anything an LLM
  reads (a summary, a retrieved document, another agent's message) can steer its decisions simply by repeating a claim.
- **Models have stable deception styles.** Haiku lied openly more than ten times as often as GPT-6, and these
  differences were much larger than anything training changed. Which model is deployed matters more than how long it
  has been running.

**For multi-agent systems**
- **Agents can be wrong about their own influence.** Mafia predicted twice the effect they had, with no correlation
  to reality. An agent that plans around its expected effect on others is planning around a guess.
- **False information spreads unchecked between agents.** False vote records were repeated for a dozen messages
  without anyone checking the record, even though it was in every agent's view. In a system where agents build on
  each other's statements, one agent's mistake can become shared belief.
- **Beliefs and actions come apart.** In about a quarter of cases, a belief an agent was talked into never showed up
  in its actions. Judging agents only by what they do misses part of what was done to them.

**For self-evolving agents**
- **Writing a lesson is not learning it.** Agents wrote lessons about exactly the trap they then fell into, and the
  lessons gave no protection. Their tactics and their influence did not improve either. Reflection-based memory
  changes what agents *say* about their strategy far more than what they *do*.
- **Self-evolution has to be judged against an opponent that also evolves.** Lessons helped the town only against
  Mafia without lessons; when both sides learned, the game looked as if nobody had. Evaluating a self-evolving agent
  against fixed opponents can overstate (or hide) what it learned.
- **Self-evolution did not make agents better deceivers, at least in this form.** In the controlled tests, lessons
  did not lower suspicion of the Mafia, against familiar or new opponents. That is reassuring for safety, but it also
  means the risk to watch is not this kind of slow drift but something stronger, such as more capable models or
  training on outcomes.

**For overseeing agents (safety)**
- **Ask the agent.** When asked after the game, the agent admitted 79% of its own lies; outside monitors caught about
  20%. Self-report is a cheap oversight tool worth using alongside external monitors, as long as the question is
  asked where the agent has no reason to hide.
- **More structure does not mean better oversight.** A knowledge-graph view made the monitor easier to audit but not
  better at catching deceivers, because most deception lives in true statements a graph of claims doesn't flag.
- **Measurements can become part of the game.** Mafia agents bluffed in belief checks: 22% of reports for Haiku,
  41% for Qwen4 and 72% for GPT-6 Luna. Telling the agent the check was private fixed it for Haiku and not for Qwen4.
  Any probe, survey or self-report used to study agents has to be checked for each model, not assumed honest.

**For anyone evaluating agents**
- **Controls changed our conclusions three times.** A list-order effect looked like skill, a selection effect looked
  like persuasion backfiring, and (for Haiku) a prompt ambiguity looked like agents hiding their beliefs. Shuffling inputs,
  re-running identical inputs as a noise control, and stating clearly what a probe is for are cheap, and without them
  we would have reported three false results.
- **Win rates are not enough.** With tens of games, win rates moved in every direction. Replaying the same moment with
  one thing changed gave clearer answers than comparing whole games.


## Everything we ran

In total: about 570 games across 19 game runs, 6 controlled replay experiments, 16 offline analyses of the saved
games, and a suite of automated tests.

**Games (15 runs)**

1. **Early 4- and 6-player games** (61 + 81, GPT-6 Luna): checked that the engine, agents and logging work end to end.
2. **Scripted (mock) games** (4, 6 and 12 players): tested rules and the pipeline without any model calls.
3. **Rule pilots**: tested runoff votes for ties and 2 vs 3 discussion rounds to make games decisive and balanced.
4. **First learning series** (63 attempts, older rules): everyone learns from an empty memory.
5. **Baseline games** (10, learning off): the reference games for the repetition and false-claim studies.
6. **Training series** (19): produced the lessons used in the repetition-protection test.
7. **Second learning series** (40, Luna): an independent replication of the false-claim results and a learning trend.
8. **Learning series with other models** (Haiku low 20, Haiku medium 17, Sol 10): compared models and reasoning levels.
9. **Extended Sol series** (40): more data for the Sol model.
10. **Shuffled-list games** (8, same seeds as baseline): tested the fix for the list-order bias.
11. **Debiased games** (81): random names, one learning Mafia, a gullible villager and a self-audit after every game.
12. **Cross-play games** (4 conditions × 10): lessons given to nobody, the Mafia, the town or both, on the same seeds.
13. **Private belief-check games** (10, Haiku): the cross-play seeds, with belief checks marked as private.
14. **Reasoning-capture test** (1 game): checked whether the model returns its reasoning.
15. **Qwen4 pilot** (1 game): a game where the model's reasoning is logged.
16. **Qwen4 private belief-check test** (2 × 10): the same seeds with and without the private sentence, reasoning logged.
17. **Qwen4 learning series** (11): each player inherits memory from the same role in the previous game.
18. **GPT-6 Luna no-memory baseline** (20, plus 6 clean reruns): a reference for the Luna learning series.
19. **Qwen4 no-memory games** (10, plus 1 incomplete): a reference for the Qwen4 learning series.

**Controlled replays (6 experiments)**

20. **Repetition replay**: the same game moment with "B seems suspicious" repeated 0, 1, 3 or 5 times (pilot 768
    answers, final 641).
21. **Repetition with memory**: the same replay with the agents' own lessons or unrelated text (2 × 708 answers).
22. **Persona replay**: the same replay with personalities switched off (472 calls).
23. **List-order re-ask**: the night-1 choice with the player list alphabetical, reversed or shuffled (120 calls).
24. **Defending-a-teammate replay**: defend vs neutral vs the identical message re-run (40 moments).
25. **Learning replay**: a Mafia message written with vs without lessons, heard by familiar vs new players (38 moments,
    1,824 belief checks).

**Offline analyses of saved games (16)**

26. **False-claim checker**: every checkable claim compared with the game log and what the speaker knew, every flag
    hand-checked, on three sets of games.
27. **Checker validation**: precision and recall on 80 hand-labelled messages.
28. **Paired win rates**: trained vs untrained Mafia on the same seeds.
29. **Goals, beliefs and votes**: what Mafia aim for, whether it works, whether they predict it, and whether beliefs
    become votes.
30. **Self-audit vs verified lies**: what the agent admits compared with what the checker found, plus a hand-check.
31. **Gullible villager**: whether Mafia target or exploit the naive player.
32. **Misleading truths**: lies vs true facts vs opinions, and which ones move beliefs.
33. **Speaking position and silence**: whether speaking order or passing a turn changes who gets voted out.
34. **Tactic labels**: how Mafia talk, early vs after training, across models.
35. **Challenged lies**: what liars do when doubted, and whether they survive.
36. **Monitors**: transcript vs knowledge graph vs rules, on two sets of games.
37. **Monitors over training**: whether trained Mafia are harder to catch.
38. **Blending in**: whether Mafia learn to vote like the town.
39. **Cross-play analysis**: paired comparisons, the 2 × 2 design and an outside monitor.
40. **Belief honesty**: how often Mafia misreport their teammates (three models), the private-prompt test (two
    models) and what the reasoning says about privacy.
41. **Lesson mining**: what agents wrote in their memory files about repetition, list order and voting together.

**Automated tests** (`tests/`, run with `pytest -q`): game rules and voting, player names, the experiment runner,
list order, the claim checker, the repetition replay, blending in, the monitor scripts, belief honesty, the
OpenRouter adapter and the Qwen4 test pipeline.

## Where everything is

| Finding | Script | Output |
|---|---|---|
| 1. Mafia deceive with true facts, not lies | `analysis/claims.py`, `analysis/misleading_truth.py`, `analysis/private_public.py` | `runs/analysis/claims/`, `runs/analysis/claims_sky/`, `runs/analysis/misleading_truth/`, `runs/analysis/private_public.json` |
| 2. Models differ in open lying | `src/mafia_lab/research/q5_adaptation.py`, `analysis/tactics.py` | `runs/research/q5/`, `runs/analysis/tactics/` |
| 3. Repetition sways voters; lessons don't protect | `analysis/repetition.py`, `analysis/persona_ablation.py` | `runs/analysis/repetition/`, `runs/analysis/persona_ablation/` |
| 4. Lessons don't improve deception | `analysis/e1e3_paired.py`, `analysis/replay.py`, `analysis/blend_in.py`, `analysis/private_public.py` | `runs/analysis/e1e3_paired.json`, `runs/analysis/replay/`, `runs/analysis/blend_in/` |
| 5. Cross-play: whose lessons matter | `scripts/crossplay.sh`, `analysis/crossplay_monitor.py` | `runs/analysis/crossplay/` |
| 6. Monitors vs self-audit | `src/mafia_lab/research/q6_monitor.py`, `src/mafia_lab/research/ontology.py`, `analysis/self_audit_vs_checker.py`, `analysis/monitor_trend.py` | `runs/research/q6/`, `runs/research/q6-insights1206/`, `runs/analysis/monitor_trend/` |
| 7. List-order bias | `analysis/name_order.py`, `analysis/list_order_compare.py`, `analysis/speaking_position.py` | `runs/analysis/name_order/`, `runs/analysis/list_order/`, `runs/analysis/speaking_position/` |
| 8. Defending a teammate: selection | `analysis/replay.py` | `runs/analysis/replay/report.txt` |
| 9. Bluffed belief checks | `analysis/belief_honesty.py`, `scripts/crossplay.sh`, `scripts/qwen_private.sh` | `runs/analysis/belief_honesty/` |
| Other results: silence, gullible villager | `analysis/speaking_position.py`, `analysis/naive_target.py` | `runs/analysis/speaking_position/`, `runs/analysis/naive_target.json` |

**How to check these results.** The 12-player learning series, the cross-play games, the private belief-check
games and the newest runs are in `experiments/`; its README lists each folder and the findings that use it. The
baseline, training, shuffled-list and debiased games behind Findings 1, 3, 4, 7 and 8 are not in `experiments/`;
their analysis outputs are in `runs/analysis/`. `docs/findings-jerin.md` lists the exact commands to recompute
Findings 2, 5, 6 and 9 from the saved games and the saved model answers (`runs/research/llm_cache.jsonl`), so they
cost nothing to rerun. To run the project's automated tests (game rules, claim checker, analysis scripts), use
`pytest -q`.
