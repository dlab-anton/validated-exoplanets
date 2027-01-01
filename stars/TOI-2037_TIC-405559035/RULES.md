# Rules and full measurements: TOI-2037

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2037.01 | TOI-2037.02 |
|---|---|---|
| Period (days) | 11.151773 ± 0.000043 | 5.547058 ± 0.000020 |
| Middle of a transit (BJD, TDB) | 2458747.6657 ± 0.0044 | 2458739.1579 ± 0.0036 |
| Length of the transit (hours) | 4.68 ± 0.13 | 3.481 +0.097 −0.073 |
| Depth (parts per million) | 679 ± 48 | 576 ± 37 |
| Radius (Earth radii) | 3.25 ± 0.16 | 2.93 +0.17 −0.14 |
| Size of the orbit (AU) | 0.1037 ± 0.0026 | 0.0656 ± 0.0016 |
| Equilibrium temperature, no reflection (K) | 1033 ± 18 | 1298 ± 23 |
| Transits measured | 16 | 31 |
| Public TRICERATOPS alone (FPP) | FPP 1.1 %, NFPP 0.0069 %; without 14 pixel-excluded neighbours FPP 1 %, NFPP below 0.0001 % | FPP 0.79 %, NFPP 0.0025 %; without 14 pixel-excluded neighbours FPP 0.79 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.42 % | 0.29 % |
| With all additions (FPP) | 0.23 % | 0.13 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-2037: 1.201 ± 0.055 solar radii, 1.213 ± 0.095 solar masses, 6295 ± 142 K, 262.37 ± 0.73 parsecs away, TESS magnitude 10.67, right ascension 234.86138, declination 55.15360 degrees (epoch 2000).

Names of this star: TOI-2037, TIC 405559035, Gaia DR3 and DR4 1598133725701738112, 2MASS J15392673+5509129, WISE J153926.71+550912.7, TYC 3872-01424-1, TYC 3872-1424-1, APASS 56921245, Gaia DR2 1598133725701738112, UCAC4 726-050751. Also written: TOI2037, TIC-405559035, TIC405559035.

Names of the planets: TOI-2037.01, TIC 405559035.01; TOI-2037.02, TIC 405559035.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.23 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.13 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2037.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 16 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.1 times, with the measured noise; 21.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 18.0 minutes later than halfway between the odd ones, 1.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 60.2 per cent of searches, from 20 orbits (15 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.10, permutation p 0.24 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.3e-27, from 9 sectors. The likeliest other one is 1598133970515477888, 74.9 arcsec away, with 2.3e-27; it would need an eclipse of 15.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.3e-27, from 9 sectors. The likeliest other one is 1598133970515477888, 74.9 arcsec away, with 2.3e-27; it would need an eclipse of 15.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.043 to 1.1 g/cm3, and this one has 0.99 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00036 that the period is another one. The equation alone says 3.6e-35. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0024 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.25 Earth radii, with its error up to 3.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25157012) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.48801 (limit 0.5). classifier score is not an FPP; I also use 2 newer TESS sectors (13 to 16 transits, signal-to-noise ratio 7.7 to 15.1), pixel images excluding 3 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 12 sources before the first publication on 2026-12-13 (10.5281/zenodo.25157012) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

**TOI-2037.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 32 transits of which at least half was watched, 31 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.7 times, with the measured noise; 22.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 8 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 93.8 per cent of searches, from 39 orbits (29 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.45, permutation p 0.0023 over 50000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3e-35, from 9 sectors. The likeliest other one is 1598133970515477888, 74.9 arcsec away, with 3e-35; it would need an eclipse of 13.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3e-35, from 9 sectors. The likeliest other one is 1598133970515477888, 74.9 arcsec away, with 3e-35; it would need an eclipse of 13.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.073 to 1.3 g/cm3, and this one has 0.99 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00032 that the period is another one. The equation alone says 2e-44. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0015 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.93 Earth radii, with its error up to 3.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25157012) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-13 (10.5281/zenodo.25157012) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 12 sources before the first publication on 2026-12-13 (10.5281/zenodo.25157012) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2037.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-2037.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2037_TIC-405559035.json](TOI-2037_TIC-405559035.json): machine-readable summary
- [TOI-2037.01_transit_folded_light.csv](TOI-2037.01_transit_folded_light.csv): the numbers that the folded light in TOI-2037.01_transit.svg is drawn with
- [TOI-2037.02_transit_folded_light.csv](TOI-2037.02_transit_folded_light.csv): the numbers that the folded light in TOI-2037.02_transit.svg is drawn with
- [TOI-2037.01_folded-light.csv](TOI-2037.01_folded-light.csv), [TOI-2037.01_transits.csv](TOI-2037.01_transits.csv): folded light curve and individual transits
- [TOI-2037.02_folded-light.csv](TOI-2037.02_folded-light.csv), [TOI-2037.02_transits.csv](TOI-2037.02_transits.csv): folded light curve and individual transits
- [TOI-2037_TIC-405559035_light-curve-files.csv](TOI-2037_TIC-405559035_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
