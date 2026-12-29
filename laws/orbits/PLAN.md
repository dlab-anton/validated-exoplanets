# Close pairs in the astrometry of Gaia DR4: plan

Written 28 December 2026, 05:25, before any position was looked at. Known: the form of one file (EPOCH_ASTROMETRY, TIC 284738182), my rough simulation (hidden/orbit_look.py), counts of the catalogues.

## What is asked
The odds count bound companions with periods above 2,500 days (TRICERATOPS, Moe & Di Stefano 2017). Those closer than .06 arcsec are seen by no picture. Does the path of the star over the 5.5 years of DR4 speak for or against each of them?

## Data
EPOCH_ASTROMETRY (DataLink): for each passage and detector the measured place along the scan (mas, against a fixed place), its time, scan angle and parallax factor, and whether Gaia's own solution used it. Taken: what it used (flag T), without passages marked as double peak or blended. The measurements of one passage are joined to one (weighted by their formal errors), for they share the attitude.

## One equation
place along the scan = five parameters (place, motion, parallax; free) + orbit of the centre of light + noise.
- **Orbit of the centre of light:** size a x plx x (B - F), B = q/(1+q) the share of the mass, F the share of the light of the companion; so an equal pair hides. Mass, light and contrast of the companion are tied as TRICERATOPS ties them.
- **Free by published laws:** form of the orbit e by Moe & Di Stefano (2017): p(e) ~ e^eta, eta = .6 - .7/(log P - .5), up to 1-(P/2 d)^(-2/3); direction, tilt, phase: any, evenly on the sphere and in time.
- **Noise** of a passage: formal error, a scatter s common to all passages of a star, and a slow wander (terms in t^2 and t^3 along both axes) that all stars have. s: a law for each brightness (and colour), learned from quiet stars, not from the catalogue; every star may have more or less within that law, and it is integrated over. The wander likewise.
- **Result:** B(P, contrast) = mean over orbits of p(path | orbit) / p(path | no companion). It is the weight of a drawn companion of this period and contrast. Only for orbits that put the companion closer than .06 arcsec at Gaia's time: there the centre of light is what Gaia measures. For the others the law from RUWE stays. The two are never multiplied: where the astrometry is used, it replaces RUWE.

## Stars
- **Quiet stars** that teach the noise: those that images saw single (experiments/hidden, 337) and half of the planet hosts below. Images do not see close pairs, so real ones are among them: the law of s is taken from the core (cut at 5 robust widths in ln s), and what lies outside is counted.
- **(b) Single stars:** hosts of planets with a mass measured to 4 sigma, one star in the system by the NASA Exoplanet Archive: 150 found by speeds and 250 by transits, by lot, G 6 to 14.5. Half teach, half test.
- **(a) Known orbits:** all stars of SB9 (Pourbaix et al. 2004, VizieR B/sb9) with an orbit of 1,000 to 40,000 days and fainter than 6 mag; all of the Sixth Orbit Catalog (USNO) with 3 to 100 years, a below .12 arcsec, fainter than 6 mag. Dwarfs (absolute G above 2.5) count; giants are told beside. DR4's own orbits are not used, neither as truth nor in choosing.
- None of these binaries teaches anything. If a fault of the program has to be looked for, 20 of SB9 by lot serve for it and leave the test.
- Stars of exam 2 stay out by script (TIC number by place).

## The number that counts
For each real companion: B at its period and at the masses that its orbit allows (two spectra: q; one spectrum: every tilt with its mass, evenly in the cosine; visual orbit: the contrast of the catalogue). How many have B < .1, < .01, by period (1,000-2,500 d; 2,500-5,000; 5,000-10,000; longer) and mass ratio (< .3, .3 to .6, .6 to .85, above). With Jeffreys' interval. The share with B < .1 is the floor.
And for the single stars of the test half: how small is B, by period and contrast; how many of them look like a pair (B > 100 somewhere).

## Passes
B < .1 for not more than 1 in 20 of the known companions of 2,500 to 20,000 days (interval may reach further; told as it is); and the middle B over the companions that the odds count (closer than .06 arcsec, contrast .5 to 4 mag) is below .5 for the TESS losers, else it is not worth it.
If a class (twins, long periods, faint stars) fails, B is set to 1 there, found on half of the binaries and tested on the other half.

## Then
Odds of all losers with FPP .015 to .1 (TESS and K2, samples 1 to 3), floor included, and how many cross.

## After the 20 stars for finding faults (dev.json), before the test
Nothing in the equation was changed. 19 of 20 stand out (ln B from 51 to 590,657); one, SB9 1516, speaks against (RUWE 1.02 in DR4); it stays among the 20 and is told.
The archive's list question does not work, so files come one by one; 60 of 300 giants of SB9 are taken by lot; giants of ORB6 are not asked.
Order of the test: closed stars out (tic.json), the 20 out, stars without an answer counted and named. "Closer than .06 arcsec" is the middle of the distances that the known orbit gives at 2017.5.
SB9 1516 was the wrong star: the match by place took the brightest within 2.5 arcsec (G 7.6), the orbit is that of a fainter one (V 8.3). So the match now takes the star whose light fits best (G against V of both stars together, less .15), and none if that is more than .5 mag off for stars bluer than Bp-Rp 1.5 (1.0 for redder ones). Done before the test.

## Result (28 December 2026)
HOLDS: of 75 known companions of dwarfs with 2,500 to 20,000 days, closer than .06 arcsec, 1 has B < .1 (1.3 %, 0 to 7.2). Table: result.txt. Single stars of the test half: middle B over the companions that the odds count .011 (hosts found by speeds) and .034 (by transits).
Of the 11 near dwarfs of all periods that B speaks against, 8 are orbits of ORB6 without a contrast in the catalogue: I had set 1.5 mag for them, and for some the companion is dark (HD 202206 c). They stay in the count.
Floor for the odds: all near dwarfs at face value, (11+1/2)/(244+1) = .047, more than the .02 of the line itself.

## Pictures speak both ways, asked in two steps (written 28 December 2026, before any trial of this form)
Order of the coordinator: the path first; then the pictures for ALL signals with FPP below .06 after the path, passers too, and they may speak for a companion as well as against.
1. Quiet star: as before (weights only fall, floor .084). Bumps of single stars reach the limit of "quiet", so below it nothing is raised.
2. Something stands out (gain above the limit that 1 of 100 single stars exceeds): the companion counts as there, 1e6 times (our own number; it must only be so large that a larger one changes nothing: tried with 1e4 and 1e8). Where and how bright: by the measured errors of 219 surveyed pairs that show (hidden/shows_law.py). Nothing counts less for such a star, no floor.
   A first version of this rule had a box by hand (25 mas or 15 per cent; .3 brighter to 5 mag fainter). The 219 pairs showed that 17 of 100 fall outside it, so it was thrown away before any trial.
   The 219 pairs are of both halves (teach and test) of the pictures' own test. No star of the truth test was taken out of them or put in for it.
3. Neither quiet nor standing out (width or chi only): the pictures say nothing.
The test: the 63 false signals and 41 planets of truth_signals.json, passing = middle FPP < .015 and nfpp_plain < .001, seeds as before. It HOLDS if no false signal passes that did not pass in the form before (TOI-133.01, KOI-6443.01, KOI-4620.01). Planets that fall are named with the reason, and stay in the count.
Trials used again: where the form does not change them (path at or above .06; quiet; unclear). New: the path alone for all below .06 now, and the new form for all that show a companion.

### Result of the two steps (28 December 2026)
HOLDS: false signals passing 3 of 63 (the same three as before: TOI-133.01, KOI-4620.01, KOI-6443.01; none new). Planets passing 39 of 41 (40 before). Table: result_two_step.txt.
- Falls: TIC 197643976 (.0040 to .066): the pictures show something at .056 arcsec with 3 per cent of the light, gain 194 against a limit of 98 that rests on 40 single stars. Whether it is a star is not known. It stays in the count.
- Does not fall: TIC 403224672, companion at .44 arcsec, 5.6 mag fainter, FPP 0 as before.
- KOI-8252.01 (false) .053 to .066: did not pass before either.
- The number "as there": 1e6 and 1e8 give the same within the scatter of the trials (.066 and .059; .066 and .050), but 1e4 does NOT (TIC 197643976: .015). So the answer for such a star hangs on taking the companion as sure. That is the cautious side and our own choice, not a measured chance.
- By the way the limit is set about 1 of 100 single stars shows something. Such a planet is held back wrongly.

### Decision of the coordinator (28 December 2026): the odds take the path ALONE
Path alone 3 of 63 and 40 of 41; path and pictures (both ways) 3 of 63 and 39 of 41, where a choice of ours (how sure a companion near the limit is) decides the one planet. So a use of the pictures for the odds could not be shown. Branch dr4 stays at c054fac for the program (in dev); de21627 stays on its branch with this result. What a picture shows is told beside the signal, not counted. test_fpp was not run to its end for de21627 (it waited in the queue of the odds; 41 of the 47 tests and more had gone through when it was stopped).

## All 112 signals of the samples that reach the odds, path alone (written before the run)
Program c054fac, no picture file in the records. Trials directly, 14 processes: seeds 1 to 8; 101 to 120 more where the middle FPP is .0075 to .03 or nfpp_plain .0005 to .002. The same seeds without the path, so that before and after differ by the path only. Order by lot (seed 1), so that the first 60 are a fair share. Passing: middle FPP < .015 and nfpp_plain < .001. The factor for several planets of one star is not in it.

## Mends of the path in the odds (28 December 2026, branch mend-where; written before the trials)
From the unfriendly reading (board/01) and from priors.py of TRICERATOPS:
1. Kepler's equation: Newton's steps ran away for up to 1 of 1,000 long, flat orbits. Now begun at pi: always solved.
2. TRICERATOPS counts third stars of an eclipsing pair (lnprior_bound_EB) from 10 days on, not from 2,500 as I had written. The table began at 2,239 days and its first row was held for all shorter ones, so 10 to 2,239 days were weighed down without a test. Now: the table begins at 1,122 days (the known pairs of the test have 1,000 days and more; the floor comes from all of them), and shorter ones, longer than the table or more than 10 mag fainter count as without a path.
3. For stars below 1 sun the prior ties size and period by 1 sun, not by the star's mass. Undone the same way now. Not in the report.
4. M1 against M1+m: no fault. The prior is a law of periods; the table works out the true size with both masses.
Trials: all 104 signals of the truth test and all 112 of the samples again, same seeds. The truth line is the old one: no false signal passes that did not pass before.

### Truth test with the mended path (28 December 2026)
HOLDS, nothing changes sides: 3 of 63 false signals pass (the same three), 40 of 41 planets (result_mended.txt).

## The pixels in the odds (written before the trials; branch mend-where 217373e)
Each neighbour's odds are multiplied by L(neighbour)/L(target) of where.py, plus the floor of the telescope (where/mends/floors.py: TESS 10 of 424, K2 3 of 214, Kepler's place 4 of 299), at most 1 where the pixels speak against it; more than 1 where they speak for it. Nobody is left out because of the word ON TARGET.
Trials: all signals of the truth test and of the 112 whose record has where's answer and a neighbour that counts, same seeds, mended path. It HOLDS if no false signal passes that did not pass before. Reported: how many of the 112 pass more, and TOI-1208.01 whatever comes out.
