# Rules and full measurements: TOI-7357

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7357.91 | TOI-7357.92 |
|---|---|---|
| Period (days) | 16.08711 +0.00011 −0.00017 | 32.74859 ± 0.00038 |
| Middle of a transit (BJD, TDB) | 2458698.382 ± 0.011 | 2458685.2146 ± 0.0084 |
| Length of the transit (hours) | 3.51 +0.36 −0.21 | 6.25 ± 0.24 |
| Depth (parts per million) | 727 ± 69 | 860 ± 74 |
| Radius (Earth radii) | 2.99 ± 0.23 | 3.20 ± 0.18 |
| Size of the orbit (AU) | 0.1266 ± 0.0033 | 0.2011 ± 0.0052 |
| Equilibrium temperature, no reflection (K) | 793 ± 15 | 629 ± 12 |
| Transits measured | 27 | 12 |
| Public TRICERATOPS alone (FPP) | FPP 2 %, NFPP 0.00021 %; without 42 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % | FPP 1.3 %, NFPP 0.0023 %; without 42 pixel-excluded neighbours FPP 1.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.86 % | 0.56 % |
| With all additions (FPP) | 0.43 % | 0.31 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-7357: 1.048 ± 0.048 solar radii, 1.040 ± 0.083 solar masses, 5717 ± 132 K, 308.72 ± 0.98 parsecs away, TESS magnitude 11.65, right ascension 231.25620, declination 72.47123 degrees (epoch 2000).

Names of this star: TOI-7357, TIC 270494650, Gaia DR3 and DR4 1696931927859080064, 2MASS J15250149+7228162, WISE J152501.47+722816.3, TYC 4414-00095-1, TYC 4414-95-1, APASS 60275736, Gaia DR1 1696931923563999872, Gaia DR2 1696931927859080064, UCAC4 813-022161. Also written: TOI7357, TIC-270494650, TIC270494650.

Names of the planets: TOI-7357.91, TIC 270494650.91; TOI-7357.92, TIC 270494650.92.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.43 % | the same |
| without any one of the 24 rules | | the same |

**Signal 92: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.31 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7357.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 28 transits of which at least half was watched, 27 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 12.3 times, with the measured noise; 16.4 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes later than halfway between the odd ones, 1.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 37.6 per cent of searches, from 37 orbits (27 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.10, permutation p 0.23 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 6.9e-05, from 18 sectors. The likeliest other one is 1696931923564046976, 28.3 arcsec away, with 6.9e-05; it would need an eclipse of 58.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 6.9e-05, from 18 sectors. The likeliest other one is 1696931923564046976, 28.3 arcsec away, with 6.9e-05; it would need an eclipse of 58.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.079 to 4.7 g/cm3, and this one has 1.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0043 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0007 that the period is another one. The equation alone says 1.6e-26. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0046 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.99 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25480164) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-21 (10.5281/zenodo.25480164) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-21 (10.5281/zenodo.25480164) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

**TOI-7357.92: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 14 transits of which at least half was watched, 12 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 12.3 times, with the measured noise; 16.8 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 12.0 minutes later than halfway between the odd ones, 1.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 37.0 per cent of searches, from 21 orbits (8 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.00, permutation p 0.44 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 5.6e-06, from 12 sectors. The likeliest other one is 1696931923564046976, 28.3 arcsec away, with 5.5e-06; it would need an eclipse of 67.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 5.6e-06, from 12 sectors. The likeliest other one is 1696931923564046976, 28.3 arcsec away, with 5.5e-06; it would need an eclipse of 67.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.017 to 1.3 g/cm3, and this one has 1.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00055 that the period is another one. The equation alone says 1.5e-21. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0033 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.20 Earth radii, with its error up to 3.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25480164) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-21 (10.5281/zenodo.25480164) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-21 (10.5281/zenodo.25480164) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7357.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7357.92: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7357_TIC-270494650.json](TOI-7357_TIC-270494650.json): machine-readable summary
- [TOI-7357.91_transit_folded_light.csv](TOI-7357.91_transit_folded_light.csv): the numbers that the folded light in TOI-7357.91_transit.svg is drawn with
- [TOI-7357.92_transit_folded_light.csv](TOI-7357.92_transit_folded_light.csv): the numbers that the folded light in TOI-7357.92_transit.svg is drawn with
- [TOI-7357.91_folded-light.csv](TOI-7357.91_folded-light.csv), [TOI-7357.91_transits.csv](TOI-7357.91_transits.csv): folded light curve and individual transits
- [TOI-7357.92_folded-light.csv](TOI-7357.92_folded-light.csv), [TOI-7357.92_transits.csv](TOI-7357.92_transits.csv): folded light curve and individual transits
- [TOI-7357_TIC-270494650_light-curve-files.csv](TOI-7357_TIC-270494650_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
