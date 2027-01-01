# Rules and full measurements: TOI-5582

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5582.01 |
|---|---|
| Period (days) | 4.511300 ± 0.000026 |
| Middle of a transit (BJD, TDB) | 2458846.4379 ± 0.0056 |
| Length of the transit (hours) | 4.75 ± 0.11 |
| Depth (parts per million) | 780 ± 62 |
| Radius (Earth radii) | 5.17 ± 0.33 |
| Size of the orbit (AU) | 0.0594 ± 0.0014 |
| Equilibrium temperature, no reflection (K) | 1691 ± 28 |
| Transits measured | 37 |
| Public TRICERATOPS alone (FPP) | FPP 16 %, NFPP 16 %; without 78 pixel-excluded neighbours FPP 0.52 %, NFPP 0.00027 % |
| With Gaia published limits (FPP) | 0.26 % |
| With all additions (FPP) | 0.13 % |
| Part of known neighbours in it (NFPP) | 0.00032 % |
| The rules say | validated |

## The star

TOI-5582: 1.829 ± 0.084 solar radii, 1.36 ± 0.11 solar masses, 6322 ± 137 K, 528.3 ± 3.2 parsecs away, TESS magnitude 11.27, right ascension 110.63964, declination 30.41836 degrees (epoch 2000).

Names of this star: TOI-5582, TIC 392064198, Gaia DR3 and DR4 885923389478367872, 2MASS J07223351+3025058, WISE J072233.51+302506.0, TYC 2452-01060-1, TYC 2452-1060-1, APASS 49681245, Gaia DR2 885923389478367872, SDSS DR9 1237673755504804031, UCAC4 603-041414. Also written: TOI5582, TIC-392064198, TIC392064198.

Names of the planet: TOI-5582.01, TIC 392064198.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.13 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5582.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 41 transits of which at least half was watched, 37 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.5 times, with the measured noise; 24.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | does not hold | 1 of 7 parts have none: TESS S47 (266 +- 147 ppm, and 781 should be there) | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes later than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 45.5 per cent of searches, from 39 orbits (38 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.07, permutation p 0.29 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9974, all other stars together 0.0026, from 5 sectors. The likeliest other one is 885923389478368384, 15.2 arcsec away, with 0.0022; it would need an eclipse of 4.26 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9974, all other stars together 0.0026, from 5 sectors. The likeliest other one is 885923389478368384, 15.2 arcsec away, with 0.0022; it would need an eclipse of 4.26 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.024 to 0.43 g/cm3, and this one has 0.31 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00044 that the period is another one. The equation alone says 5.1e-32. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0015 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0.00017 with the neighbours' light counted right (the larger of the two; 3.2e-06 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 5.17 Earth radii, with its error up to 5.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 68 times in a row. It is left alone for 8 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5582.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5582_TIC-392064198.json](TOI-5582_TIC-392064198.json): machine-readable summary
- [TOI-5582.01_transit_folded_light.csv](TOI-5582.01_transit_folded_light.csv): the numbers that the folded light in TOI-5582.01_transit.svg is drawn with
- [TOI-5582.01_folded-light.csv](TOI-5582.01_folded-light.csv), [TOI-5582.01_transits.csv](TOI-5582.01_transits.csv): folded light curve and individual transits
- [TOI-5582_TIC-392064198_light-curve-files.csv](TOI-5582_TIC-392064198_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
