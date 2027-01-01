# Rules and full measurements: TOI-7665

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7665.01 | TOI-7665.02 |
|---|---|---|
| Period (days) | 24.303058 +0.000041 −0.000030 | 9.027011 ± 0.000021 |
| Middle of a transit (BJD, TDB) | 2458536.3465 +0.0020 −0.0023 | 2458524.3659 ± 0.0044 |
| Length of the transit (hours) | 2.938 +0.084 −0.071 | 2.85 +0.10 −0.08 |
| Depth (parts per million) | 966 ± 56 | 422 ± 32 |
| Radius (Earth radii) | 2.29 ± 0.14 | 1.450 ± 0.079 |
| Size of the orbit (AU) | 0.1527 ± 0.0044 | 0.0783 ± 0.0021 |
| Equilibrium temperature, no reflection (K) | 509 ± 11 | 711 ± 16 |
| Transits measured | 7 | 19 |
| Public TRICERATOPS alone (FPP) | FPP 2.4 %, NFPP 0.19 %; without 256 pixel-excluded neighbours FPP 2.2 %, NFPP below 0.0001 % | FPP 5.7 %, NFPP 0.47 %; without 255 pixel-excluded neighbours FPP 5.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.39 % | 1 % |
| With all additions (FPP) | 0.28 % | 0.66 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-7665: 0.694 ± 0.034 solar radii, 0.798 ± 0.074 solar masses, 4953 ± 132 K, 64.953 ± 0.044 parsecs away, TESS magnitude 9.79, right ascension 124.66003, declination -40.61868 degrees (epoch 2000).

Names of this star: TOI-7665, TIC 182992572, Gaia DR3 and DR4 5539580687319404288, 2MASS J08183842-4037072, WISE J081838.35-403707.4, TYC 7664-01951-1, TYC 7664-1951-1, APASS 20151082, Gaia DR2 5539580687319404288, UCAC4 247-025227. Also written: TOI7665, TIC-182992572, TIC182992572.

Names of the planets: TOI-7665.01, TIC 182992572.01; TOI-7665.02, TIC 182992572.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.28 % | the same |
| without any one of the 22 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.66 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7665.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 18.9 times, with the measured noise; 25.6 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.0 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 89.3 per cent of searches, from 12 orbits (8 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.8e-05, from 7 sectors. The likeliest other one is 5539580683020090752, 17.7 arcsec away, with 7e-06; it would need an eclipse of 54.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.8e-05, from 7 sectors. The likeliest other one is 5539580683020090752, 17.7 arcsec away, with 7e-06; it would need an eclipse of 54.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.87 to 10 g/cm3, and this one has 3.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0028 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00025 that the period is another one. The equation alone says 1e-10. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.29 Earth radii, with its error up to 2.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25126686) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25126686) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 10 sources before the first publication on 2026-12-12 (10.5281/zenodo.25126686) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-7665.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 19 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.8 times, with the measured noise; 18.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.0 minutes earlier than halfway between the odd ones, 1.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 42.5 per cent of searches, from 25 orbits (20 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00023, from 8 sectors. The likeliest other one is 5539580683020090752, 17.7 arcsec away, with 0.00011; it would need an eclipse of 23.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00023, from 8 sectors. The likeliest other one is 5539580683020090752, 17.7 arcsec away, with 0.00011; it would need an eclipse of 23.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.13 to 3.7 g/cm3, and this one has 3.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0066 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00044 that the period is another one. The equation alone says 3.6e-29. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0069 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 9.3e-47 with the neighbours' light counted right (the larger of the two; 1.9e-49 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.45 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25126686) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25126686) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 10 sources before the first publication on 2026-12-12 (10.5281/zenodo.25126686) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7665.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7665.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7665_TIC-182992572.json](TOI-7665_TIC-182992572.json): machine-readable summary
- [TOI-7665.01_transit_folded_light.csv](TOI-7665.01_transit_folded_light.csv): the numbers that the folded light in TOI-7665.01_transit.svg is drawn with
- [TOI-7665.02_transit_folded_light.csv](TOI-7665.02_transit_folded_light.csv): the numbers that the folded light in TOI-7665.02_transit.svg is drawn with
- [TOI-7665.01_folded-light.csv](TOI-7665.01_folded-light.csv), [TOI-7665.01_transits.csv](TOI-7665.01_transits.csv): folded light curve and individual transits
- [TOI-7665.02_folded-light.csv](TOI-7665.02_folded-light.csv), [TOI-7665.02_transits.csv](TOI-7665.02_transits.csv): folded light curve and individual transits
- [TOI-7665_TIC-182992572_light-curve-files.csv](TOI-7665_TIC-182992572_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
