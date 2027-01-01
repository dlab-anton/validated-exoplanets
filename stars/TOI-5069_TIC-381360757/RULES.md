# Rules and full measurements: TOI-5069

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5069.01 |
|---|---|
| Period (days) | 8.86111 +0.00012 −0.00019 |
| Middle of a transit (BJD, TDB) | 2459448.2367 ± 0.0067 |
| Length of the transit (hours) | 6.52 ± 0.29 |
| Depth (parts per million) | 320 ± 31 |
| Radius (Earth radii) | 3.51 ± 0.21 |
| Size of the orbit (AU) | 0.0924 ± 0.0023 |
| Equilibrium temperature, no reflection (K) | 1371 ± 25 |
| Transits measured | 12 |
| Public TRICERATOPS alone (FPP) | FPP 0.24 %, NFPP 0.006 %; without 28 pixel-excluded neighbours FPP 0.24 %, NFPP 0.00015 % |
| With Gaia published limits (FPP) | 0.14 % |
| With all additions (FPP) | 0.099 % |
| Part of known neighbours in it (NFPP) | 0.00016 % |
| The rules say | validated |

## The star

TOI-5069: 1.874 ± 0.086 solar radii, 1.37 ± 0.11 solar masses, 6311 ± 152 K, 228.22 ± 0.71 parsecs away, TESS magnitude 9.64, right ascension 46.92081, declination 15.32487 degrees (epoch 2000).

Names of this star: TOI-5069, HD 19401, TIC 381360757, Gaia DR3 and DR4 31262585911461120, 2MASS J03074099+1519294, WISE J030740.99+151929.0, TYC 1225-01305-1, TYC 1225-1305-1, APASS 42873477, Gaia DR2 31262585911461120, UCAC4 527-005562. Also written: TOI5069, HD-19401, HD19401, TIC-381360757, TIC381360757.

Names of the planet: TOI-5069.01, TIC 381360757.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.099 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5069.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 13 transits of which at least half was watched, 12 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.0 times, with the measured noise; 18.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 24.0 minutes later than halfway between the odd ones, 1.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 37.1 per cent of searches, from 15 orbits (13 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9982, all other stars together 0.0018, from 5 sectors. The likeliest other one is 31261829997226112, 25.9 arcsec away, with 0.0007; it would need an eclipse of 41.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9982, all other stars together 0.0018, from 5 sectors. The likeliest other one is 31261829997226112, 25.9 arcsec away, with 0.0007; it would need an eclipse of 41.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.011 to 0.31 g/cm3, and this one has 0.29 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00099 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0004 that the period is another one. The equation alone says 2.9e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0.00056 with the neighbours' light counted right (the larger of the two; 1.6e-06 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.51 Earth radii, with its error up to 3.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-18 (10.5281/zenodo.25385989) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-18 (10.5281/zenodo.25385989) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 22 sources before the first publication on 2026-12-18 (10.5281/zenodo.25385989) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 9 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5069.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5069_TIC-381360757.json](TOI-5069_TIC-381360757.json): machine-readable summary
- [TOI-5069.01_transit_folded_light.csv](TOI-5069.01_transit_folded_light.csv): the numbers that the folded light in TOI-5069.01_transit.svg is drawn with
- [TOI-5069.01_folded-light.csv](TOI-5069.01_folded-light.csv), [TOI-5069.01_transits.csv](TOI-5069.01_transits.csv): folded light curve and individual transits
- [TOI-5069_TIC-381360757_light-curve-files.csv](TOI-5069_TIC-381360757_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
