# Rules and full measurements: TOI-2016

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2016.01 | TOI-2016.02 |
|---|---|---|
| Period (days) | 6.816113 +0.000012 −0.000015 | 2.4590274 ± 0.0000025 |
| Middle of a transit (BJD, TDB) | 2458957.6206 +0.0013 −0.0011 | 2458957.74846 ± 0.00090 |
| Length of the transit (hours) | 2.840 ± 0.053 | 1.926 +0.035 −0.030 |
| Depth (parts per million) | 1188 ± 93 | 1046 ± 56 |
| Radius (Earth radii) | 2.81 ± 0.15 | 2.59 +0.17 −0.14 |
| Size of the orbit (AU) | 0.0687 ± 0.0015 | 0.03491 ± 0.00079 |
| Equilibrium temperature, no reflection (K) | 868 ± 14 | 1217 ± 19 |
| Transits measured | 18 | 49 |
| Public TRICERATOPS alone (FPP) | FPP 1.4 %, NFPP below 0.0001 %; without 29 pixel-excluded neighbours FPP 1.4 %, NFPP below 0.0001 % | FPP 1.3 %, NFPP below 0.0001 %; without 29 pixel-excluded neighbours FPP 1.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.32 % | 0.3 % |
| With all additions (FPP) | 0.16 % | 0.17 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-2016: 0.805 ± 0.037 solar radii, 0.930 ± 0.067 solar masses, 5259 ± 112 K, 115.21 ± 0.14 parsecs away, TESS magnitude 10.41, right ascension 246.79752, declination 42.68747 degrees (epoch 2000).

Names of this star: TOI-2016, TIC 219508169, Gaia DR3 and DR4 1381401262105578624, 2MASS J16271141+4241149, WISE J162711.36+424115.6, TYC 3069-01509-1, TYC 3069-1509-1, APASS 52836224, Gaia DR2 1381401262105578624, SDSS DR9 1237655348895351015, UCAC4 664-061639. Also written: TOI2016, TIC-219508169, TIC219508169.

Names of the planets: TOI-2016.01, TIC 219508169.01; TOI-2016.02, TIC 219508169.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.16 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.17 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2016.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 19 transits of which at least half was watched, 18 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.0 times, with the measured noise; 31.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 69.1 per cent of searches, from 22 orbits (20 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.17, permutation p 0.12 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1e-25, from 6 sectors. The likeliest other one is 1381400437471856896, 63.7 arcsec away, with 1e-25; it would need an eclipse of 17.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1e-25, from 6 sectors. The likeliest other one is 1381400437471856896, 63.7 arcsec away, with 1e-25; it would need an eclipse of 17.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.44 to 2.9 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0016 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00018 that the period is another one. The equation alone says 7.3e-43. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0017 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.81 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-10 (10.5281/zenodo.25129186) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.992 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 19 sources before the first publication on 2026-12-10 (10.5281/zenodo.25129186) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 7 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

**TOI-2016.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 53 transits of which at least half was watched, 49 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 20.0 times, with the measured noise; 37.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 52.8 per cent of searches, from 58 orbits (47 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.07, permutation p 0.29 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3.8e-22, from 6 sectors. The likeliest other one is 1381400437471856896, 63.7 arcsec away, with 3.8e-22; it would need an eclipse of 15.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3.8e-22, from 6 sectors. The likeliest other one is 1381400437471856896, 63.7 arcsec away, with 3.8e-22; it would need an eclipse of 15.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.45 to 3.4 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0017 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00018 that the period is another one. The equation alone says 1e-84. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.59 Earth radii, with its error up to 2.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-10 (10.5281/zenodo.25129186) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.04 (limit 0.015), NFPP 0.00413 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.995193 (limit 0.5). I use 4 newer TESS sectors (18 to 49 transits, signal-to-noise ratio 14.3 to 20.0), pixel images excluding 8 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 19 sources before the first publication on 2026-12-10 (10.5281/zenodo.25129186) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 7 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2016.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Period of TOI-2016.02: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2016_TIC-219508169.json](TOI-2016_TIC-219508169.json): machine-readable summary
- [TOI-2016.01_transit_folded_light.csv](TOI-2016.01_transit_folded_light.csv): the numbers that the folded light in TOI-2016.01_transit.svg is drawn with
- [TOI-2016.02_transit_folded_light.csv](TOI-2016.02_transit_folded_light.csv): the numbers that the folded light in TOI-2016.02_transit.svg is drawn with
- [TOI-2016.01_folded-light.csv](TOI-2016.01_folded-light.csv), [TOI-2016.01_transits.csv](TOI-2016.01_transits.csv): folded light curve and individual transits
- [TOI-2016.02_folded-light.csv](TOI-2016.02_folded-light.csv), [TOI-2016.02_transits.csv](TOI-2016.02_transits.csv): folded light curve and individual transits
- [TOI-2016_TIC-219508169_light-curve-files.csv](TOI-2016_TIC-219508169_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
