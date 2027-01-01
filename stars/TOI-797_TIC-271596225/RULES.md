# Rules and full measurements: TOI-797

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-797.02 | TOI-797.03 |
|---|---|---|
| Period (days) | 4.1400066 ± 0.0000039 | 2.7309694 +0.0000038 −0.0000031 |
| Middle of a transit (BJD, TDB) | 2458327.4173 ± 0.0010 | 2458327.4626 ± 0.0018 |
| Length of the transit (hours) | 1.112 ± 0.035 | 1.308 ± 0.058 |
| Depth (parts per million) | 689 ± 43 | 476 ± 32 |
| Radius (Earth radii) | 1.374 ± 0.089 | 1.055 ± 0.070 |
| Size of the orbit (AU) | 0.03931 ± 0.00068 | 0.02980 ± 0.00050 |
| Equilibrium temperature, no reflection (K) | 606.3 ± 8.7 | 696.4 ± 9.9 |
| Transits measured | 206 | 319 |
| Public TRICERATOPS alone (FPP) | FPP 22 %, NFPP 0.083 %; without 94 pixel-excluded neighbours FPP 22 %, NFPP below 0.0001 % | FPP 9.5 %, NFPP 0.82 %; without 94 pixel-excluded neighbours FPP 8.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 5.7 % | 1.54 % |
| With all additions (FPP) | 4.6 % | 1.2 % |
| With the factor for several planets (FPP) | 0.088 % | same |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-797: 0.475 ± 0.020 solar radii, 0.472 ± 0.024 solar masses, 3620 ± 86 K, 56.113 ± 0.034 parsecs away, TESS magnitude 11.71, right ascension 108.56173, declination -74.60254 degrees (epoch 2000).

Names of this star: TOI-797, TIC 271596225, Gaia DR3 and DR4 5262540590756812032, 2MASS J07141480-7436089, WISE J071415.02-743610.4, WISE J071415.03-743610.4, AP J07141480-7436089, APASS 33638726, GALAH 170107004801054, Gaia DR2 5262540590756812032, UCAC4 077-007262, WISEA J071415.03-743610.4. Also written: TOI797, TIC-271596225, TIC271596225.

Names of the planets: TOI-797.02, TIC 271596225.02; TOI-797.03, TIC 271596225.03.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.088 % | the same |
| without the other planets of the star | 4.6 % | **candidate** |
| without any one of the 24 rules | | the same |

**Signal 03: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.2 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-797.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 221 transits of which at least half was watched, 206 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 17.1 times, with the measured noise; 22.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 14 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 1.3 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 85.2 per cent of searches, from 262 orbits (212 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.17, permutation p 0.78 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 5e-05, from 43 sectors. The likeliest other one is 5262540590756153472, 6.8 arcsec away, with 3.2e-05; it would need an eclipse of 93.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 5e-05, from 43 sectors. The likeliest other one is 5262540590756153472, 6.8 arcsec away, with 3.2e-05; it would need an eclipse of 93.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 1.8 to 35 g/cm3, and this one has 6.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00088, as the star has 1 other sound signal. Taken alone it is 0.046 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00022 that the period is another one. The equation alone says 2.7e-67. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.00093 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.37 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25479244) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.51 (limit 0.015), NFPP 0.0513 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.994667 (limit 0.5). I use 30 newer TESS sectors (58 to 206 transits, signal-to-noise ratio 3.3 to 17.1), pixel images excluding 23 neighbours, Gaia companion limits, the multi-planet factor of 54 (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 19 sources before the first publication on 2026-12-21 (10.5281/zenodo.25479244) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-797.03: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 347 transits of which at least half was watched, 319 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.9 times, with the measured noise; 20.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 13 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 7.9 minutes earlier than halfway between the odd ones, 1.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 43.5 per cent of searches, from 383 orbits (303 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.05, permutation p 0.31 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9973, all other stars together 0.0027, from 43 sectors. The likeliest other one is 5262540590756153472, 6.8 arcsec away, with 0.0022; it would need an eclipse of 63.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9973, all other stars together 0.0027, from 43 sectors. The likeliest other one is 5262540590756153472, 6.8 arcsec away, with 0.0022; it would need an eclipse of 63.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.18 to 13 g/cm3, and this one has 6.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00031 that the period is another one. The equation alone says 6.2e-56. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.06 Earth radii, with its error up to 1.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25479244) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.963215 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 19 sources before the first publication on 2026-12-21 (10.5281/zenodo.25479244) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-797.02: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Period of TOI-797.03: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-797_TIC-271596225.json](TOI-797_TIC-271596225.json): machine-readable summary
- [TOI-797.02_transit_folded_light.csv](TOI-797.02_transit_folded_light.csv): the numbers that the folded light in TOI-797.02_transit.svg is drawn with
- [TOI-797.03_transit_folded_light.csv](TOI-797.03_transit_folded_light.csv): the numbers that the folded light in TOI-797.03_transit.svg is drawn with
- [TOI-797.02_folded-light.csv](TOI-797.02_folded-light.csv), [TOI-797.02_transits.csv](TOI-797.02_transits.csv): folded light curve and individual transits
- [TOI-797.03_folded-light.csv](TOI-797.03_folded-light.csv), [TOI-797.03_transits.csv](TOI-797.03_transits.csv): folded light curve and individual transits
- [TOI-797_TIC-271596225_light-curve-files.csv](TOI-797_TIC-271596225_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
