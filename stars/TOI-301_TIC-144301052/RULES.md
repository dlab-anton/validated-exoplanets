# Rules and full measurements: TOI-301

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-301.01 |
|---|---|
| Period (days) | 3.7440168 ± 0.0000038 |
| Middle of a transit (BJD, TDB) | 2458356.9288 ± 0.0023 |
| Length of the transit (hours) | 3.173 ± 0.054 |
| Depth (parts per million) | 1858 ± 82 |
| Radius (Earth radii) | 7.48 ± 0.45 |
| Size of the orbit (AU) | 0.0510 ± 0.0013 |
| Equilibrium temperature, no reflection (K) | 1650 ± 30 |
| Transits measured | 37 |
| Public TRICERATOPS alone (FPP) | FPP 4.5 %, NFPP below 0.0001 %; without 22 pixel-excluded neighbours FPP 4.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.3 % |
| With all additions (FPP) | 1.3 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-301: 1.646 ± 0.076 solar radii, 1.245 ± 0.096 solar masses, 6028 ± 138 K, 636.4 ± 4.5 parsecs away, TESS magnitude 12.07, right ascension 354.29749, declination -42.01026 degrees (epoch 2000.0).

Names of this star: TOI-301, TIC 144301052, Gaia DR3 and DR4 6535464989145617920, 2MASS J23371139-4200369, WISE J233711.37-420037.0, WISE J233711.37-420037.1, APASS 22095667, Gaia DR2 6535464989145617920, UCAC4 240-183758. Also written: TOI301, TIC-144301052, TIC144301052.

Names of the planet: TOI-301.01, TIC 144301052.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.3 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-301.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 38 transits of which at least half was watched, 37 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 25.1 times, with the measured noise; 34.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 66.9 per cent of searches, from 44 orbits (38 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.03, permutation p 0.35 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 5e-36, from 7 sectors. The likeliest other one is 6535465233959597312, 187.4 arcsec away, with 5e-36; it would need an eclipse of 6.49 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 5e-36, from 7 sectors. The likeliest other one is 6535465233959597312, 187.4 arcsec away, with 5e-36; it would need an eclipse of 6.49 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.35 to 1.3 g/cm3, and this one has 0.39 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00015 that the period is another one. The equation alone says 3.7e-116. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.015 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 7.48 Earth radii, with its error up to 7.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE and what others saw show none. But the velocities of Gaia vary (p = 2e-09, goodness 5.1, 57 transits; the test of Katz et al. 2023). One of its 57 single speeds makes that (-45.1 +/- 6.7 km/s, 61 km/s from the others); the other 56 agree within their errors (goodness 0.5; a star varies above 4). That is told, and the published limits do not ask for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-301.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-301_TIC-144301052.json](TOI-301_TIC-144301052.json): machine-readable summary
- [TOI-301.01_transit_folded_light.csv](TOI-301.01_transit_folded_light.csv): the numbers that the folded light in TOI-301.01_transit.svg is drawn with
- [TOI-301.01_folded-light.csv](TOI-301.01_folded-light.csv), [TOI-301.01_transits.csv](TOI-301.01_transits.csv): folded light curve and individual transits
- [TOI-301_TIC-144301052_light-curve-files.csv](TOI-301_TIC-144301052_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
