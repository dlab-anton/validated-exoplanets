# Rules and full measurements: TOI-714

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-714.01 | TOI-714.02 |
|---|---|---|
| Period (days) | 4.3239280 ± 0.0000032 | 10.177572 ± 0.000011 |
| Middle of a transit (BJD, TDB) | 2458326.3494 ± 0.0010 | 2458327.5072 +0.0018 −0.0015 |
| Length of the transit (hours) | 1.664 ± 0.029 | 2.096 ± 0.056 |
| Depth (parts per million) | 958 ± 40 | 1021 ± 54 |
| Radius (Earth radii) | 1.464 ± 0.085 | 1.537 ± 0.093 |
| Size of the orbit (AU) | 0.04048 ± 0.00072 | 0.0716 ± 0.0012 |
| Equilibrium temperature, no reflection (K) | 600.5 ± 8.9 | 451.4 ± 6.6 |
| Transits measured | 126 | 56 |
| Public TRICERATOPS alone (FPP) | FPP 5 %, NFPP below 0.0001 %; without 54 pixel-excluded neighbours FPP 5 %, NFPP below 0.0001 % | FPP 5.8 %, NFPP 0.00023 %; without 54 pixel-excluded neighbours FPP 5.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.69 % | 0.86 % |
| With all additions (FPP) | 0.51 % | 0.72 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-714: 0.473 ± 0.020 solar radii, 0.471 ± 0.024 solar masses, 3643 ± 88 K, 53.783 ± 0.031 parsecs away, TESS magnitude 11.54, right ascension 92.39174, declination -53.82348 degrees (epoch 2000).

Names of this star: TOI-714, TIC 219195044, Gaia DR3 and DR4 5500474185452572032, 2MASS J06093401-5349245, WISE J060934.12-534923.4, WISE J060934.13-534923.2, APASS 26164735, GALAH 171206005101305, Gaia DR2 5500474185452572032, UCAC4 181-007319. Also written: TOI714, TIC-219195044, TIC219195044.

Names of the planets: TOI-714.01, TIC 219195044.01; TOI-714.02, TIC 219195044.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.51 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.72 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-714.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 133 transits of which at least half was watched, 126 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 25.6 times, with the measured noise; 33.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 27 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 1.2 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 19.2 per cent of searches, from 167 orbits (138 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.02, permutation p 0.47 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.2e-05, from 28 sectors. The likeliest other one is 5500474181156453376, 14.4 arcsec away, with 2.1e-05; it would need an eclipse of 24.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.2e-05, from 28 sectors. The likeliest other one is 5500474181156453376, 14.4 arcsec away, with 2.1e-05; it would need an eclipse of 24.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 1 to 9.3 g/cm3, and this one has 6.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0051 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00012 that the period is another one. The equation alone says 1.4e-157. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0054 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.46 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.07, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25489286) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.19 (limit 0.015), NFPP 0.00873 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.99647 (limit 0.5). I use 20 newer TESS sectors (39 to 126 transits, signal-to-noise ratio 8.4 to 25.6), pixel images excluding 9 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 18 sources before the first publication on 2026-12-21 (10.5281/zenodo.25489286) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-714.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 60 transits of which at least half was watched, 56 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 20.4 times, with the measured noise; 26.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 18 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes later than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 7.7 per cent of searches, from 79 orbits (57 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.11, permutation p 0.22 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.3e-05, from 28 sectors. The likeliest other one is 5500474181156453376, 14.4 arcsec away, with 2.2e-05; it would need an eclipse of 25.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.3e-05, from 28 sectors. The likeliest other one is 5500474181156453376, 14.4 arcsec away, with 2.2e-05; it would need an eclipse of 25.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.98 to 12 g/cm3, and this one has 6.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0072 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00022 that the period is another one. The equation alone says 7.3e-100. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0077 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.54 Earth radii, with its error up to 1.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.07, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25489286) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.16 (limit 0.015), NFPP 0.00515 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.993278 (limit 0.5). I use 20 newer TESS sectors (16 to 56 transits, signal-to-noise ratio 5.7 to 20.4), pixel images excluding 9 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 18 sources before the first publication on 2026-12-21 (10.5281/zenodo.25489286) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-714.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-714.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-714_TIC-219195044.json](TOI-714_TIC-219195044.json): machine-readable summary
- [TOI-714.01_transit_folded_light.csv](TOI-714.01_transit_folded_light.csv): the numbers that the folded light in TOI-714.01_transit.svg is drawn with
- [TOI-714.02_transit_folded_light.csv](TOI-714.02_transit_folded_light.csv): the numbers that the folded light in TOI-714.02_transit.svg is drawn with
- [TOI-714.01_folded-light.csv](TOI-714.01_folded-light.csv), [TOI-714.01_transits.csv](TOI-714.01_transits.csv): folded light curve and individual transits
- [TOI-714.02_folded-light.csv](TOI-714.02_folded-light.csv), [TOI-714.02_transits.csv](TOI-714.02_transits.csv): folded light curve and individual transits
- [TOI-714_TIC-219195044_light-curve-files.csv](TOI-714_TIC-219195044_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
