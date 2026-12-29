# Which star loses the light: the test, fixed before any of its light is seen

Written 27 December 2026, by order of the main session (task `where`). Changes later stand at the end, with their reason.

## Question
Can the program say by itself, for each signal, which star the dip comes from, with a chance that is honest: ON TARGET, OTHER STAR or NOT DECIDED?

## Who
- **Target must win (set P):** transiting planets of TESS (TOI, disposition CP or KP) with a measured mass (NASA Exoplanet Archive, pl_bmassprov "Mass" or "Msini") and a radius below 8 Earth radii. The speeds were measured on the target itself. Only small ones, for the open list holds small ones.
- **Neighbour must win (set N):** TOIs of ExoFOP with disposition FP and the word NEB in the comment (nearby eclipsing binary, by TFOP). Where the comment or a TFOP note names the star, it also has to be that star.
- Unit: the star, one signal each (lot decides). A period, an epoch, a length and a depth must be listed.
- **Left out by program:** all stars of exam2_pool/picked.json (hosts and empty ones), all 185 stars of pixels/events.json and those of known/naming.py, from which the method was learned.
- Lot: seed 20261227, draw.py. Each set in one random order. The first 60 of each are for **learning** (the constants below), the next ones for the **test** until 120 of each could be measured. A star without pixels of the mission, or whose dip is not seen in them, is counted and replaced by the next.
- Light: at most four sectors for each star, those with the most transits, the later ones first if equal (a server fetches them, 120 s or TESS-SPOC). So the test is harder than the real use, where all sectors are there.

## What is learned on the learning stars only
1. The systematic error of the place: how far the lost light of a set P planet lies from its star beyond the noise, as a law whose width may depend on how full the pixels are and how much light of others lies in the aperture. Known siblings and the calm stars of earlier work may be added.
2. How often a sector points somewhere else altogether (the tail).
3. Nothing else. The odds beforehand come from published counts: eclipsing pairs by period and depth (Kepler catalogue, Kirk et al. 2016), planets (Hsu et al. 2019).

## Words
ON TARGET: all other stars together have less than 1 in 149 (2 ln B > 10, very strong in Kass and Raftery 1995, as elsewhere in the program). OTHER STAR: the target has less than that. Else NOT DECIDED. The chances themselves go on to the odds.

## Reported, for set P and set N each
- Right, wrong and not decided, with the 95 % range of Clopper and Pearson. Wrong: P called OTHER STAR, N called ON TARGET.
- For N with a named star: how often the likeliest other star is that one.
- Sum of the stated chances of error against the wrong ones found (is it honest?), and the same in bins of the stated chance.
- The rule of today (measure.neighbour, 3 sigma each) on the same stars: how often it leaves a doubt on P, and how often it passes N.
- By brightness, by crowding, by the number of sectors. Seconds, memory and gigabytes for each signal.
- Each wrong one is looked at by hand and told, also where the label of the list seems wrong. The count is not changed by that.

## It passes if
at most 2 of 120 of each set are wrong. If not, it does not go in as a judge, only as a number beside the rule of today.

## Additions, 27 December 2026, 23:35, after the learning stars and before any star of the test was measured
1. Learning set as run: P 59 of 60 measured, N 51 of 60 (the others: dip not seen, or no file of the mission at MAST).
2. The common error of the place is a Student law with 1 degree of freedom (cost 6541.4; 2: 6541.8; 4: 6543.0; normal: 6543.5). Learned from P alone: common .15", each sector .56", a sector that points elsewhere 1/171. No separate law for full pixels: 3 stars only, and they ask for none.
3. The word OTHER STAR is also given if the lost light lies where no listed star explains it well, for then too it is not the target. ON TARGET is not given then.
4. A dip below 4 sigma in the sectors that were fetched counts as "not seen", as in the learning set, and is replaced by the next star.
5. With this law the learning stars gave: P 52 on target, 0 wrong, 7 not decided; N 46 other star, 0 wrong, 5 not decided (these stars taught the law, so this is no test).

## Result, 28 December 2026 (result_frozen.txt)
P: 95 right, 0 wrong, 25 not decided. N: 105 right, 3 wrong, 12 not decided. **By the line above (at most 2 wrong of each) it does not pass as a judge.** Looked at by hand afterwards: the last word of the observers calls two of the three (TOI-4261, 1977) pairs of stars on the target itself ("Master Disp: EB"), and for the third (TOI-1025, saturated) they saw the event on the target through an aperture of 2.9 arcsec. The count is not changed by that.
After the test two things were mended that change no word of the test: the place without a star is also looked for when the pixel files differ in size, and many stars are drawn at once.
