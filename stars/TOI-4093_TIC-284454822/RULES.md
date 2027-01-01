# Rules and full measurements: TOI-4093

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4093.01 | TOI-4093.02 |
|---|---|---|
| Period (days) | 10.472199 ± 0.000015 | 17.703326 ± 0.000044 |
| Middle of a transit (BJD, TDB) | 2458688.1307 ± 0.0021 | 2458695.4646 ± 0.0027 |
| Length of the transit (hours) | 3.461 ± 0.048 | 4.219 ± 0.073 |
| Depth (parts per million) | 1723 ± 63 | 1614 ± 80 |
| Radius (Earth radii) | 3.48 ± 0.13 | 3.40 ± 0.13 |
| Size of the orbit (AU) | 0.0904 ± 0.0023 | 0.1276 ± 0.0032 |
| Equilibrium temperature, no reflection (K) | 780 ± 15 | 657 ± 13 |
| Transits measured | 84 | 42 |
| Public TRICERATOPS alone (FPP) | FPP 2.9 %, NFPP 2.1 %; without 115 pixel-excluded neighbours FPP 0.84 %, NFPP below 0.0001 % | FPP 4.3 %, NFPP 2.9 %; without 115 pixel-excluded neighbours FPP 1.46 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.31 % | 0.56 % |
| With all additions (FPP) | 0.16 % | 0.23 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-4093: 0.800 ± 0.038 solar radii, 0.930 ± 0.082 solar masses, 5439 ± 137 K, 260.34 ± 0.70 parsecs away, TESS magnitude 12.15, right ascension 290.73879, declination 59.43143 degrees (epoch 2000).

Names of this star: TOI-4093, TIC 284454822, Gaia DR3 and DR4 2239441032408799360, 2MASS J19225730+5925531, WISE J192257.25+592552.5, APASS 57837560, Gaia DR2 2239441032408799360, UCAC4 748-058419. Also written: TOI4093, TIC-284454822, TIC284454822.

Names of the planets: TOI-4093.01, TIC 284454822.01; TOI-4093.02, TIC 284454822.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.16 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.23 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4093.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 90 transits of which at least half was watched, 84 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 30.4 times, with the measured noise; 42.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 32 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 96.1 per cent of searches, from 113 orbits (82 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.9e-05, from 39 sectors. The likeliest other one is 2239441028111373952, 17.5 arcsec away, with 1.6e-05; it would need an eclipse of 42.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.9e-05, from 39 sectors. The likeliest other one is 2239441028111373952, 17.5 arcsec away, with 1.6e-05; it would need an eclipse of 42.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.49 to 2.5 g/cm3, and this one has 2.6. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0016 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 8.7e-05 that the period is another one. The equation alone says 3.2e-185. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.002 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.48 Earth radii, with its error up to 3.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25130095) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25130095) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 11 sources before the first publication on 2026-12-12 (10.5281/zenodo.25130095) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

**TOI-4093.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 49 transits of which at least half was watched, 42 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 21.4 times, with the measured noise; 30.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 17 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 48.1 per cent of searches, from 70 orbits (46 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.1e-05, from 26 sectors. The likeliest other one is 2239441028111373952, 17.5 arcsec away, with 1.2e-05; it would need an eclipse of 40.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.1e-05, from 26 sectors. The likeliest other one is 2239441028111373952, 17.5 arcsec away, with 1.2e-05; it would need an eclipse of 40.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.45 to 2.3 g/cm3, and this one has 2.6. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00063 that the period is another one. The equation alone says 0.00051. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0027 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.40 Earth radii, with its error up to 3.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25130095) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25130095) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 11 sources before the first publication on 2026-12-12 (10.5281/zenodo.25130095) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4093.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-4093.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4093_TIC-284454822.json](TOI-4093_TIC-284454822.json): machine-readable summary
- [TOI-4093.01_transit_folded_light.csv](TOI-4093.01_transit_folded_light.csv): the numbers that the folded light in TOI-4093.01_transit.svg is drawn with
- [TOI-4093.02_transit_folded_light.csv](TOI-4093.02_transit_folded_light.csv): the numbers that the folded light in TOI-4093.02_transit.svg is drawn with
- [TOI-4093.01_folded-light.csv](TOI-4093.01_folded-light.csv), [TOI-4093.01_transits.csv](TOI-4093.01_transits.csv): folded light curve and individual transits
- [TOI-4093.02_folded-light.csv](TOI-4093.02_folded-light.csv), [TOI-4093.02_transits.csv](TOI-4093.02_transits.csv): folded light curve and individual transits
- [TOI-4093_TIC-284454822_light-curve-files.csv](TOI-4093_TIC-284454822_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
