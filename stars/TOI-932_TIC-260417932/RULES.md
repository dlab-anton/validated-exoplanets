# Rules and full measurements: TOI-932

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-932.01 | TOI-932.02 |
|---|---|---|
| Period (days) | 19.310628 ± 0.000015 | 7.985604 ± 0.000010 |
| Middle of a transit (BJD, TDB) | 2458334.4526 ± 0.0013 | 2458326.3604 ± 0.0020 |
| Length of the transit (hours) | 3.737 ± 0.042 | 2.858 +0.062 −0.078 |
| Depth (parts per million) | 1355 ± 37 | 556 ± 25 |
| Radius (Earth radii) | 2.54 +0.17 −0.12 | 1.634 +0.092 −0.070 |
| Size of the orbit (AU) | 0.1247 ± 0.0027 | 0.0691 ± 0.0015 |
| Equilibrium temperature, no reflection (K) | 519.2 ± 9.4 | 698 ± 13 |
| Transits measured | 33 | 83 |
| Public TRICERATOPS alone (FPP) | FPP 0.76 %, NFPP below 0.0001 %; without 63 pixel-excluded neighbours FPP 0.76 %, NFPP below 0.0001 % | FPP 4.1 %, NFPP below 0.0001 %; without 63 pixel-excluded neighbours FPP 4.1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.14 % | 0.93 % |
| With all additions (FPP) | 0.083 % | 0.57 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-932: 0.701 ± 0.038 solar radii, 0.691 ± 0.051 solar masses, 4538 ± 102 K, 85.370 ± 0.075 parsecs away, TESS magnitude 10.74, right ascension 95.94125, declination -54.57817 degrees (epoch 2000).

Names of this star: TOI-932, TIC 260417932, Gaia DR3 and DR4 5499671713762981248, 2MASS J06234590-5434414, WISE J062345.85-543441.0, TYC 8538-00926-1, TYC 8538-926-1, APASS 25183519, Gaia DR2 5499671713762981248, UCAC4 178-008199. Also written: TOI932, TIC-260417932, TIC260417932.

Names of the planets: TOI-932.01, TIC 260417932.01; TOI-932.02, TIC 260417932.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.083 % | the same |
| without any one of the 22 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.57 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-932.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 37 transits of which at least half was watched, 33 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 42.0 times, with the measured noise; 57.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 25 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 95.8 per cent of searches, from 52 orbits (37 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.7e-119, from 24 sectors. The likeliest other one is 5499671438885078016, 77.7 arcsec away, with 2.7e-119; it would need an eclipse of 54.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.7e-119, from 24 sectors. The likeliest other one is 5499671438885078016, 77.7 arcsec away, with 2.7e-119; it would need an eclipse of 54.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.97 to 3.6 g/cm3, and this one has 2.8 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00083 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 5e-05 that the period is another one. The equation alone says 5.1e-147. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.00099 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.54 Earth radii, with its error up to 2.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25167966) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-13 (10.5281/zenodo.25167966) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 16 sources before the first publication on 2026-12-13 (10.5281/zenodo.25167966) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-932.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 90 transits of which at least half was watched, 83 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 24.7 times, with the measured noise; 32.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 24 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes later than halfway between the odd ones, 1.2 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 71.6 per cent of searches, from 119 orbits (83 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3e-05, from 32 sectors. The likeliest other one is 5499671709466547968, 26.5 arcsec away, with 2.2e-05; it would need an eclipse of 71.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3e-05, from 32 sectors. The likeliest other one is 5499671709466547968, 26.5 arcsec away, with 2.2e-05; it would need an eclipse of 71.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.28 to 3.4 g/cm3, and this one has 2.8 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0057 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00012 that the period is another one. The equation alone says 2.5e-127. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0061 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.63 Earth radii, with its error up to 1.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25167966) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-13 (10.5281/zenodo.25167966) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 16 sources before the first publication on 2026-12-13 (10.5281/zenodo.25167966) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-932.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-932.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-932_TIC-260417932.json](TOI-932_TIC-260417932.json): machine-readable summary
- [TOI-932.01_transit_folded_light.csv](TOI-932.01_transit_folded_light.csv): the numbers that the folded light in TOI-932.01_transit.svg is drawn with
- [TOI-932.02_transit_folded_light.csv](TOI-932.02_transit_folded_light.csv): the numbers that the folded light in TOI-932.02_transit.svg is drawn with
- [TOI-932.01_folded-light.csv](TOI-932.01_folded-light.csv), [TOI-932.01_transits.csv](TOI-932.01_transits.csv): folded light curve and individual transits
- [TOI-932.02_folded-light.csv](TOI-932.02_folded-light.csv), [TOI-932.02_transits.csv](TOI-932.02_transits.csv): folded light curve and individual transits
- [TOI-932_TIC-260417932_light-curve-files.csv](TOI-932_TIC-260417932_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
