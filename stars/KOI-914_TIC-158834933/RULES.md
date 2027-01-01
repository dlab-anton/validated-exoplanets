# Rules and full measurements: KOI-914

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-914.01 |
|---|---|
| Period (days) | 3.8866546 ± 0.0000095 |
| Middle of a transit (BJD, TDB) | 2454967.7576 ± 0.0022 |
| Length of the transit (hours) | 3.077 ± 0.067 |
| Depth (parts per million) | 587 ± 15 |
| Radius (Earth radii) | 2.532 ± 0.084 |
| Size of the orbit (AU) | 0.0478 ± 0.0012 |
| Equilibrium temperature, no reflection (K) | 1238 ± 32 |
| Transits measured | 318 |
| Public TRICERATOPS alone (FPP) | FPP 11 %, NFPP 8.7 %; without 12 pixel-excluded neighbours FPP 2.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.3 % |
| With all additions (FPP) | 1.2 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-914: 0.983 ± 0.055 solar radii, 1.015 ± 0.086 solar masses, 5669 ± 151 K, 1131 ± 24 parsecs away, TESS magnitude 14.85, right ascension 288.72661, declination 44.60750 degrees (epoch 2000).

Names of this star: KOI-914, KIC 8552201, KIC 8552202, TIC 158834933, Gaia DR3 and DR4 2127129355607745664, 2MASS J19145439+4436270, WISE J191454.38+443627.1, Gaia DR2 2127129355607745664, UCAC4 674-069855. Also written: KOI914, KIC-8552201, KIC8552201, KIC-8552202, KIC8552202, TIC-158834933, TIC158834933.

Names of the planet: KOI-914.01, KIC 8552201.01, KIC 8552202.01, TIC 158834933.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 30 % | **candidate** |
| without what others wrote | 1.2 % | the same |
| with larger errors of the light curve | 1.1 % | the same |
| with a heavier star | 1.3 % | the same |
| with a lighter star | 0.9 % | the same |
| with circular orbits | 1e+02 % | **candidate** |
| with half the background stars | 1 % | the same |
| with twice the background stars | 1.1 % | the same |
| with the colours that TRICERATOPS itself uses | 1.4 % | the same |
| with circular orbits and heavier star together | 1e+02 % | **candidate** |
| without any one of the 25 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-914.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 336 transits of which at least half was watched, 318 of them well enough to be measured alone | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 42.6 times, with the measured noise; 55.2 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | 1 of 17 parts have none: Kepler Q1 (261 +- 96 ppm, and 588 should be there) | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.5 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 75.0 per cent of searches, from 355 orbits (309 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.40, permutation p 0.98 over 2000 shuffles, 31 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00017, from the place that the Kepler project measured (DR25). The likeliest other one is 2127129351308101504, 12.0 arcsec away, with 0.00013; it would need an eclipse of 138 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00017, from the place that the Kepler project measured (DR25). The likeliest other one is 2127129351308101504, 12.0 arcsec away, with 0.00013; it would need an eclipse of 138 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.086 to 1.2 g/cm3, and this one has 1.5. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 5.8e-05 that the period is another one. The equation alone says 0. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | in Kepler DR25 the period is 3.89 days (at most 12 days, score 1.00), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 2.53 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 66 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-914.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-914_TIC-158834933.json](KOI-914_TIC-158834933.json): machine-readable summary
- [KOI-914.01_transit_folded_light.csv](KOI-914.01_transit_folded_light.csv): the numbers that the folded light in KOI-914.01_transit.svg is drawn with
- [KOI-914.01_folded-light.csv](KOI-914.01_folded-light.csv), [KOI-914.01_transits.csv](KOI-914.01_transits.csv): folded light curve and individual transits
- [KOI-914_TIC-158834933_light-curve-files.csv](KOI-914_TIC-158834933_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
