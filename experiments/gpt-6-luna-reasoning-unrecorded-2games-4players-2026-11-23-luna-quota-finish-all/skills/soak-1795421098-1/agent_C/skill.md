# Private Mafia Memory

## 1. Generalized Memory
In a four-player game, generic calls for reads are weak evidence. Track who turns pressure into a specific suspicion and how others respond; compare vote choices with their stated reasoning. An investigation result identifying someone as non-mafia is useful, but does not identify which other player is mafia.

## 2. Opponent Impressions
- **agent_A** (high): Investigated as non-mafia. Publicly asked for concrete reasoning, then expressed mild suspicion of B because B's case against C relied on a generic opening. Voted for B and was eliminated at night. Evidence: b4c889eba7374610b3555a9bc55b2fbb, evt_00038, evt_00060, evt_00079, evt_00089. Alternative: The investigation result is direct evidence for non-mafia; the public statements and vote could still reflect ordinary uncertainty.
- **agent_B** (low): Was the first to name a suspect, expressing mild wariness of C's generic opening, then later shifted to mild suspicion of A. Voted for A and was eliminated by the vote; no role was disclosed. Evidence: b4c889eba7374610b3555a9bc55b2fbb, evt_00036, evt_00061, evt_00079, evt_00080. Alternative: In a low-information discussion, the shift in suspicion and vote may be reasonable town play; elimination alone does not establish alignment.
- **agent_D** (low): Initially called for opening reads, then said they would lean toward whoever gave a specific, testable suspicion. Later pressured C for not offering one and voted for C. Evidence: b4c889eba7374610b3555a9bc55b2fbb, evt_00015, evt_00039, evt_00058, evt_00079. Alternative: D's pressure and vote may reflect a sincere attempt to get useful information from a cautious discussion.
