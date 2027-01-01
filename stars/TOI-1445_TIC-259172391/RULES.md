# Rules and full measurements: TOI-1445

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1445.01 | TOI-1445.02 |
|---|---|---|
| Period (days) | 9.813068 ± 0.000014 | 4.7841767 +0.0000077 −0.0000062 |
| Middle of a transit (BJD, TDB) | 2458687.5839 ± 0.0017 | 2458683.5239 ± 0.0018 |
| Length of the transit (hours) | 4.141 ± 0.061 | 3.191 ± 0.041 |
| Depth (parts per million) | 753 ± 34 | 432 ± 24 |
| Radius (Earth radii) | 3.03 ± 0.13 | 2.28 ± 0.11 |
| Size of the orbit (AU) | 0.0927 ± 0.0021 | 0.0576 ± 0.0013 |
| Equilibrium temperature, no reflection (K) | 985 ± 26 | 1250 ± 34 |
| Transits measured | 82 | 173 |
| Public TRICERATOPS alone (FPP) | FPP 1.3 %, NFPP 0.029 %; without 68 pixel-excluded neighbours FPP 1.3 %, NFPP below 0.0001 % | FPP 2.2 %, NFPP 0.0022 %; without 68 pixel-excluded neighbours FPP 2.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.44 % | 0.77 % |
| With all additions (FPP) | 0.18 % | 0.39 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-1445: 1.089 ± 0.052 solar radii, 1.116 ± 0.086 solar masses, 5951 ± 186 K, 213.79 ± 0.47 parsecs away, TESS magnitude 10.61, right ascension 292.76768, declination 71.49739 degrees (epoch 2000).

Names of this star: TOI-1445, TIC 259172391, Gaia DR3 and DR4 2263555212190732160, 2MASS J19310423+7129506, WISE J193104.25+712950.5, TYC 4452-01342-1, TYC 4452-1342-1, APASS 60097928, Gaia DR2 2263555212190732160, UCAC4 808-027473. Also written: TOI1445, TIC-259172391, TIC259172391.

Names of the planets: TOI-1445.01, TIC 259172391.01; TOI-1445.02, TIC 259172391.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.18 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.39 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1445.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 89 transits of which at least half was watched, 82 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 23.9 times, with the measured noise; 50.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 23 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes later than halfway between the odd ones, 1.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 32.6 per cent of searches, from 109 orbits (78 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.16, permutation p 0.14 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 5.6e-05, from 39 sectors. The likeliest other one is 2263558162831409280, 12.6 arcsec away, with 3.2e-05; it would need an eclipse of 5.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 5.6e-05, from 39 sectors. The likeliest other one is 2263558162831409280, 12.6 arcsec away, with 3.2e-05; it would need an eclipse of 5.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.085 to 1.3 g/cm3, and this one has 1.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 7.9e-05 that the period is another one. The equation alone says 8.7e-121. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0021 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.03 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25165108) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.05 (limit 0.015), NFPP 0.0109 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.988462 (limit 0.5). I use 29 newer TESS sectors (26 to 82 transits, signal-to-noise ratio 13.3 to 23.9), pixel images excluding 12 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 14 sources before the first publication on 2026-12-13 (10.5281/zenodo.25165108) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 9 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

**TOI-1445.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 183 transits of which at least half was watched, 173 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 19.4 times, with the measured noise; 38.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 16 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 39.1 per cent of searches, from 204 orbits (159 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.28, permutation p 0.028 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3.3e-05, from 41 sectors. The likeliest other one is 2263558162831409280, 12.6 arcsec away, with 2e-05; it would need an eclipse of 3.15 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3.3e-05, from 41 sectors. The likeliest other one is 2263558162831409280, 12.6 arcsec away, with 2e-05; it would need an eclipse of 3.15 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.19 to 1.4 g/cm3, and this one has 1.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0039 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00013 that the period is another one. The equation alone says 2e-92. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0041 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.28 Earth radii, with its error up to 2.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25165108) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.98078 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 14 sources before the first publication on 2026-12-13 (10.5281/zenodo.25165108) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 9 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1445.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Period of TOI-1445.02: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1445_TIC-259172391.json](TOI-1445_TIC-259172391.json): machine-readable summary
- [TOI-1445.01_transit_folded_light.csv](TOI-1445.01_transit_folded_light.csv): the numbers that the folded light in TOI-1445.01_transit.svg is drawn with
- [TOI-1445.02_transit_folded_light.csv](TOI-1445.02_transit_folded_light.csv): the numbers that the folded light in TOI-1445.02_transit.svg is drawn with
- [TOI-1445.01_folded-light.csv](TOI-1445.01_folded-light.csv), [TOI-1445.01_transits.csv](TOI-1445.01_transits.csv): folded light curve and individual transits
- [TOI-1445.02_folded-light.csv](TOI-1445.02_folded-light.csv), [TOI-1445.02_transits.csv](TOI-1445.02_transits.csv): folded light curve and individual transits
- [TOI-1445_TIC-259172391_light-curve-files.csv](TOI-1445_TIC-259172391_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
