# Night-1 list-order test

Pick position = where the chosen player sat in the list the model saw (1 = first).

| order | role | n | picked 1st in list | picked Mira | median position |
|---|---|---|---|---|---|
| alphabetical | detective | 10 | 9 (90%) | 9 | 1 |
| alphabetical | mafia | 30 | 23 (77%) | 13 | 1 |
| reversed | detective | 10 | 9 (90%) | 0 | 1 |
| reversed | mafia | 30 | 22 (73%) | 1 | 1 |
| shuffled | detective | 10 | 10 (100%) | 1 | 1 |
| shuffled | mafia | 30 | 20 (67%) | 2 | 1 |

No valid pick (no_action / defaulted): 0

Most picked names by order:
- alphabetical: 22 Mira, 14 Nico, 2 Vera, 1 Zane
- reversed: 25 Zane, 6 Yara, 4 Nico, 2 Vera
- shuffled: 7 Nico, 6 Sami, 5 Vera, 5 Zane
