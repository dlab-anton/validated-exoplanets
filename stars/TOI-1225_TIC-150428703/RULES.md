# Rules and full measurements: TOI-1225

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1225.01 | TOI-1225.02 |
|---|---|---|
| Period (days) | 13.896440 ± 0.000034 | 8.121364 +0.000011 −0.000013 |
| Middle of a transit (BJD, TDB) | 2458330.7039 ± 0.0024 | 2458333.3308 ± 0.0020 |
| Length of the transit (hours) | 3.744 ± 0.093 | 2.996 ± 0.065 |
| Depth (parts per million) | 737 ± 53 | 610 ± 45 |
| Radius (Earth radii) | 2.35 +0.15 −0.13 | 2.17 ± 0.15 |
| Size of the orbit (AU) | 0.1111 ± 0.0025 | 0.0778 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 741 ± 13 | 886 ± 16 |
| Transits measured | 67 | 104 |
| Public TRICERATOPS alone (FPP) | FPP 3.7 %, NFPP 0.89 %; without 111 pixel-excluded neighbours FPP 2.9 %, NFPP below 0.0001 % | FPP 3.3 %, NFPP 0.63 %; without 111 pixel-excluded neighbours FPP 2.7 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.1 % | 1 % |
| With all additions (FPP) | 0.53 % | 0.57 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-1225: 0.871 ± 0.042 solar radii, 0.941 ± 0.067 solar masses, 5488 ± 137 K, 252.08 ± 0.66 parsecs away, TESS magnitude 11.76, right ascension 97.16651, declination -64.59646 degrees (epoch 2000).

Names of this star: TOI-1225, TIC 150428703, Gaia DR3 and DR4 5284806938171432832, 2MASS J06283997-6435471, WISE J062839.93-643547.1, WISE J062839.93-643547.2, AP J06283997-6435471, APASS 29873680, GALAH 170114003101107, Gaia DR2 5284806938171432832, UCAC4 128-008816, WISEA J062839.93-643547.1. Also written: TOI1225, TIC-150428703, TIC150428703.

Names of the planets: TOI-1225.01, TIC 150428703.01; TOI-1225.02, TIC 150428703.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.53 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.57 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1225.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 70 transits of which at least half was watched, 67 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.6 times, with the measured noise; 24.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 10 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes later than halfway between the odd ones, 2.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 3.2 per cent of searches, from 85 orbits (60 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.13, permutation p 0.75 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.2e-05, from 34 sectors. The likeliest other one is 5284806938171433344, 14.5 arcsec away, with 7.5e-06; it would need an eclipse of 3.55 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.2e-05, from 34 sectors. The likeliest other one is 5284806938171433344, 14.5 arcsec away, with 7.5e-06; it would need an eclipse of 3.55 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.26 to 2.7 g/cm3, and this one has 2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0053 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00032 that the period is another one. The equation alone says 2.2e-43. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0056 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.35 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25489909) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.2 (limit 0.015), NFPP 0.0532 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.966068 (limit 0.5). I use 26 newer TESS sectors (24 to 67 transits, signal-to-noise ratio 4.0 to 14.6), pixel images excluding 24 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 18 sources before the first publication on 2026-12-21 (10.5281/zenodo.25489909) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-1225.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 108 transits of which at least half was watched, 104 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.8 times, with the measured noise; 22.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 10 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 57.7 per cent of searches, from 133 orbits (99 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.25, permutation p 0.9 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9997, all other stars together 0.00029, from 38 sectors. The likeliest other one is 5284806938171433344, 14.5 arcsec away, with 0.00012; it would need an eclipse of 2.94 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9997, all other stars together 0.00029, from 38 sectors. The likeliest other one is 5284806938171433344, 14.5 arcsec away, with 0.00012; it would need an eclipse of 2.94 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.33 to 3 g/cm3, and this one has 2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0057 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00035 that the period is another one. The equation alone says 4.8e-42. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.17 Earth radii, with its error up to 2.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25489909) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.986859 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 18 sources before the first publication on 2026-12-21 (10.5281/zenodo.25489909) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1225.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-1225.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1225_TIC-150428703.json](TOI-1225_TIC-150428703.json): machine-readable summary
- [TOI-1225.01_transit_folded_light.csv](TOI-1225.01_transit_folded_light.csv): the numbers that the folded light in TOI-1225.01_transit.svg is drawn with
- [TOI-1225.02_transit_folded_light.csv](TOI-1225.02_transit_folded_light.csv): the numbers that the folded light in TOI-1225.02_transit.svg is drawn with
- [TOI-1225.01_folded-light.csv](TOI-1225.01_folded-light.csv), [TOI-1225.01_transits.csv](TOI-1225.01_transits.csv): folded light curve and individual transits
- [TOI-1225.02_folded-light.csv](TOI-1225.02_folded-light.csv), [TOI-1225.02_transits.csv](TOI-1225.02_transits.csv): folded light curve and individual transits
- [TOI-1225_TIC-150428703_light-curve-files.csv](TOI-1225_TIC-150428703_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
