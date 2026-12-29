# Second test of where.py, fixed before any of its light is seen

Written 28 December 2026, by order of the main session. The first test (PLAN.md) missed its line by one: 0 of 120 planets and 3 of 120 neighbours were wrong, at most 2 of each were allowed. That line is kept, and stars that were never run decide.

## Frozen
Branch `where`, commit ee3a17b: where.py, where.json, where_prior.json, measure.py. No constant is learned again.

## Who
- **Neighbour must win (N):** (a) the 116 stars of the first draw with the numbers 240 to 355, which were never run; (b) if these do not give 120 measured signals, other TOIs called false whose comment does not have the word NEB, in the order of a new lot (seed 20261228). For both counts only the LAST WORD OF THE OBSERVERS in the observing notes of ExoFOP for this TOI: "Master Disp: NEB", "PNEB" or "NPC" (a nearby planet candidate). Everything else (EB, BEB, no word) is left out by program (draw2.py), before any light is looked at.
- **Target must win (P):** (a) the planets of the first draw that were never run: 23, not 41 as I had reported, for 18 of the 41 had been run beyond the 120 that counted; (b) then planets of TESS with a measured mass and 8 Earth radii or more, by the same lot, until 120 are measured.
- Closed stars (exam 2) and the stars that taught the method are out as before, by the same lines of program.
- A star without light, or whose dip is below 4 sigma, is counted and replaced by the next. The first 120 measured in this order count, and no others.

## Light
All sectors that saw the star and have a file with pixels of the mission (120 s, else TESS-SPOC) and a transit in it, as in real use. Not only four.

## Line
As before: at most 2 wrong of 120 in each set (P called OTHER STAR, N called ON TARGET). If a set ends with fewer than 120 measured: at most one wrong for each full 60. Both sets have to hold it. The count is not changed by anything that is found by hand afterwards.

## If it holds
`where-judge` is accepted. If not: it is said why, and nothing is changed after the fact.

## Reported
The same tables as in the first test, by the same judge.py; and the 95 % range of both tests together, as information.

## Result (28 December 2026)

HOLDS: 1 of 120 planets and 0 of 120 neighbours were wrong; 2 of each were allowed. The whole table is in result2.txt. Frozen files and draw have the hashes of fixed.txt; where.py, where.json, where_prior.json and measure.py on the server were equal to ee3a17b.

Left out within the count: P 4 (41, 50, 87, 116), N 15 (dip below 4 sigma 8, no light 6, no pixels 1), all replaced by the next in the order.

The wrong one: WASP-49 b, given to the companion at 2.26 arcseconds (needs 67 % loss there). The place lies between the two stars; the rule of today finds it .39 arcseconds from the target.

Both tests together (information): P right 198, wrong 1 (.0-2.3 %), undecided 41 of 240; N right 211, wrong 3 (.3-3.6 %), undecided 26 of 240.

The neighbours of some stars come from VizieR's copy of Gaia DR3, since ESA's own archive did not answer.
