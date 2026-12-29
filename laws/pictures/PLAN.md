# Hidden companions in the pictures of Gaia DR4: plan

Written 28 December 2026, before I looked at any star. Known at this time: the plan and the program of the bulk agent (bulk/pictures) and its first look (138 pairs of Robo-AO: real pairs show strongly; some that only Robo-AO saw show nothing), the form of one file, and Shahaf et al. 2026 (arXiv:2611.21510), whose method this is in its base. The bulk agent keeps the question which pairs are real (truth/confirmed.json).

## What the pictures are
EPOCH_IMAGE of Gaia DR4 (DataLink): for each passage (50 to 100) and each of nine CCDs the samples of a small window, 59 mas along the scan, 12 to 18 samples long, across the scan summed (fainter than about G 13) or 12 rows of .18". The star's image along the scan is about 100 mas wide. The scan angle is another one in each passage.

## What a companion does
At distance d, direction t and with the share q = 10^(-.4 m) of the star's light it adds the same image once more, q times as bright, at d cos(psi - t) along the scan. That place moves with the scan angle psi; whatever belongs to the instrument does not.

## One equation
light of a window = height x [ L(x - s) + q L(x - s - d cos(psi - t)) ] + background + noise. L is the star's own mean image for its CCD and telescope; height, shift s and background are free in every window, and any change of L that all windows share is taken out of the data and of what a companion would add alike (as in the bulk agent's look.py). For every place (d, t) this gives q^ and its error e.
**Star + companion against star alone:** ln B(d, m) = ln mean over t of N(q^(d,t); q, E) / N(q^(d,t); 0, E), with E^2 = e^2 + systematic^2. No border: B is how many times better or worse the pictures fit a companion at (d, m) than none. A companion that the odds step draws at (d, m) counts with the weight B(d, m). Where the pictures say nothing, B = 1.

## The systematic error
Learned on stars that SOAR saw single (half of them, by lot; the other half tests): how far q^/e scatters by distance, brightness and window class, and with which tail. Companions that SOAR could not see are among them, so the core is taken by quantiles and the tail by a law with wide feet (Student), whose number of freedom is fitted.
From the pairs, those left out star by star: the scatter between the brightness of a companion here (Gaia's G) and in the image of the survey (I, LP600).

## Test
On all pairs with a picture that are not refuted (truth/confirmed.json), stars left out:
1. found (largest B over all places above the value that 1 of 100 single stars has), by distance and contrast; distance and contrast against the image.
2. single stars called double, on the half that taught nothing.
3. **The number that counts:** for each real companion at its (d, m) of the image: B. How many have B < .1, < .01, < .001? A right B gives, for companions that are there, at most .1, .01, .001 of them (for any true law P(B < x | companion) <= x). Told with the interval, and separately for CONFIRMED pairs and those that one image alone saw.
4. Together with RUWE: only pairs that look like one star in DR3 (these alone are the ones that the law from RUWE leaves in). The share of them by B, against the same for all pairs. If the pictures are as good for them as for all, the two facts may be multiplied; if not, the law is measured on them alone.

## Passes
If of the pairs between .1 and 1 arcsec, up to 3.5 mag, those with B < .01 are not more than 1 in 100 beyond what chance allows (95 % interval of the share reaches 1 %), and B < .1 for at least half of all (d, m) in that range for the single stars (else it helps nothing).
If it fails in a part of the range (very close, very bright stars), B is set to 1 there, that border is found on one half of the pairs and tested on the other.

## Then
B goes into the odds step as a weight of each drawn companion beside the law from RUWE. What it does to the losers of the sample is reported. The truth test of the odds (bulk/truth/PLAN.md) has to be repeated before it counts; that one belongs to the bulk agent.

Stars of exam 2 stay out, by script; closed folders are not opened. Asked of ESA by star number only.

## Fixed after building on 32 stars of the teaching halves (16 single, 16 pairs), before the full set
1. **Quiet stars.** A companion about as bright as the star is swallowed by "the star's own image" (width 105 mas in single stars, 150 to 330 there). So the pictures speak (B other than 1) only for a star that is quiet in all three: S (largest companion), chi (fit as a whole) and width of its own image are each below the value that 1 of 100 single stars of the teaching half exceeds, per window class (0, 1, 2), and the width also not below the 1st percentile. A star that is not quiet gets B = 1 for every companion, and the word that something shows.
2. **Brightness.** The surveys measure in I, LP600 or i'. The pairs that DR4 itself lists apart (248; no picture used, band.py) give G contrast = .03 + 1.04 x theirs, with a scatter of .29 mag and wide feet (Student, 2.5). In the test each real companion is asked at its distance with this whole law of brightness: B averaged over it.
3. Range: .06 to 1 arcsec. Beyond, the windows end and Gaia lists the stars apart.
4. **Spoiled windows.** While a star crosses a CCD the gate can switch (codes above 100), and one sample then shines like a needle. No star can do that: its image gives the higher neighbour of the brightest sample at least a fifth of it. Windows with a needle (both neighbours below a tenth), with a gate code above 100, or with a misfit against the model star + companion of more than six times the middle of all windows of the star (at most one in twenty windows) are left out. Seen in stars of the teaching half (TIC 123846039, 200322593, 449050247, 5109298).
5. **More truth, entered before the test halves were looked at** (seen so far: the teaching halves, 474 files): all 114 further companions of Kepler stars between .05 and 1.05 arcsec in table 8 of Furlan et al. (2017; Keck, Palomar, Gemini, WIYN, HST ...) that are not in pairs.csv: all of them go to the test. And 130 of the 474 Kepler stars that such telescopes saw single (limit of 4 mag or more at .5 arcsec or closer), by lot: half teaches the borders for faint stars (class 2), half tests. Contrast in G: from 692 nm, LP600, F775W or i' as above (point 2); where only J, H or K was measured, by the law that the companions of table 8 with both show (fitted there, no picture used).
6. **Floor.** B is only as good as its worst surprise (a spoiled star, a wrong template). So the odds get (1-f) B + f, and f is measured by the test: the share of real companions between .06 and 1 arcsec, seen by a large telescope or twice, for which the star was quiet and B below .1, with Jeffreys' prior (k+1/2)/(n+1). 

## Result on the test halves (28 December 2026)
MISSED by the letter of the line: of pairs seen by a large telescope or twice, .1 to 1 arcsec, up to 3.5 mag, 5 of 111 have B < .01 (1.5 to 10.2 %); of all 10 of 154. Table: result_test.txt. The cases are looked at below; the numbers above stay.

### The cases (looked at after the count)
- Is there light at the place that the survey gives? In 13 of 15 asked: nothing down to about .001 of the star (at_place.py). DR4's own astrometry says the same: RUWE .94 to 1.06, no excess noise, no double peaks for all but KOI 364 (no RUWE; two parameters only).
- Are the files those stars? Yes: the light in the windows agrees with G to .02 mag.
- Would the method see them? The same companion (distance, direction, contrast of the survey) laid into the raw windows of these stars out of other windows of the star shows in all 8 trials (plant.py).
- So these companions were not there when Gaia looked. Some are faults of the surveys (KOI 6202: "another telescope" was Robo-AO in another filter, and Palomar, deeper, saw nothing; KOI 442: only one of two filters taken at once shows it). Others stay unexplained (KOI 3349: Keck in H and K; KOI 829: HST in two filters).

### What goes into the odds
The floor of point 6, at face value: 12 of 173, so (12+1/2)/(173+1) = .072; over the share of single stars that are quiet (.86): .084. It is most likely too high. It is a share for both facts of Gaia together: the pairs that the pictures miss look like single stars in the astrometry too, so it is not multiplied with the law from RUWE. A drawn companion counts min(L, L x B + .084), L from RUWE, B from the pictures.

## What it does to the odds
Two stars run whole, 8 trials each: EPIC 220288594.01 .0707 without pictures, .0678 with, .0662 with pictures that never miss (floor 0); TIC 56127667.01 .0193, .0195, .0183. So at the very best 5 to 6 % less. The run over all 37 was stopped: no signal of the sample lies so close above .015. Why (mass.txt, orbit.txt): the law from RUWE has already taken nearly all bright companions between .06 and 1 arcsec; of what is left 40 to 90 % stand closer than .06 arcsec, where no picture reaches.
First look at the next step (orbit_look.py, not calibrated): the astrometry of DR4 over 5.5 years would show the orbits of most of these close ones for bright near stars (kept: 3 to 45 % for the TESS stars), half for K2, nearly none for Kepler stars farther than 1,000 pc.
