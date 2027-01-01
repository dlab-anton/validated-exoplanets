# Rules and full measurements: EPIC 212422536

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 212422536.01 | EPIC 212422536.02 |
|---|---|---|
| Period (days) | 15.7084 ± 0.0016 | 9.8872 ± 0.0013 |
| Middle of a transit (BJD, TDB) | 2457230.4650 ± 0.0041 | 2457225.5927 ± 0.0063 |
| Length of the transit (hours) | 3.57 ± 0.13 | 2.95 ± 0.14 |
| Depth (parts per million) | 869 ± 50 | 534 ± 44 |
| Radius (Earth radii) | 2.01 ± 0.11 | 1.56 +0.11 −0.09 |
| Size of the orbit (AU) | 0.1095 ± 0.0031 | 0.0808 ± 0.0023 |
| Equilibrium temperature, no reflection (K) | 561 ± 12 | 654 ± 14 |
| Transits measured | 5 | 7 |
| Public TRICERATOPS alone (FPP) | FPP 3.5 %, NFPP below 0.0001 %; without 2 pixel-excluded neighbours FPP 3.5 %, NFPP below 0.0001 % | FPP 5.5 %, NFPP below 0.0001 %; without 2 pixel-excluded neighbours FPP 5.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.4 % | 2.3 % |
| With all additions (FPP) | 0.89 % | 1.4 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 212422536: 0.694 ± 0.038 solar radii, 0.718 ± 0.065 solar masses, 4628 ± 117 K, 292.5 ± 1.4 parsecs away, TESS magnitude 13.37, right ascension 200.35764, declination -14.40651 degrees (epoch 2000).

Names of this star: EPIC 212422536, TIC 357447277, Gaia DR3 and DR4 3608334589536194304, 2MASS J13212583-1424233, WISE J132125.79-142423.3, APASS 6163751, Gaia DR2 3608334589536194304, UCAC4 378-066640. Also written: EPIC-212422536, EPIC212422536, TIC-357447277, TIC357447277.

Names of the planets: EPIC 212422536.01, TIC 357447277.01; EPIC 212422536.02, TIC 357447277.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.89 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.4 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 212422536.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 18.5 times, with the measured noise; 24.2 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 4.7 minutes later than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 33.9 per cent of searches, from 5 orbits (3 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.17, permutation p 0.79 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.17 to 3.6 g/cm3, and this one has 3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0089 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00047 that the period is another one. The equation alone says 1.3e-17. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0097 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.01 Earth radii, with its error up to 2.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25473576) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-21 (10.5281/zenodo.25473576) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-21 (10.5281/zenodo.25473576) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 13 times in a row. It is left alone for 13 more minutes | a duty of whoever publishes |

**EPIC 212422536.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 8 transits of which at least half was watched, 7 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 12.6 times, with the measured noise; 16.3 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 38.6 per cent of searches, from 8 orbits (3 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.07, permutation p 0.57 over 2000 shuffles, 30 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 7 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 7 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.16 to 4.2 g/cm3, and this one has 3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00062 that the period is another one. The equation alone says 3e-26. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.015 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.56 Earth radii, with its error up to 1.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25473576) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-21 (10.5281/zenodo.25473576) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-21 (10.5281/zenodo.25473576) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 13 times in a row. It is left alone for 13 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 212422536.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 212422536.02: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-212422536_TIC-357447277.json](EPIC-212422536_TIC-357447277.json): machine-readable summary
- [EPIC-212422536.01_transit_folded_light.csv](EPIC-212422536.01_transit_folded_light.csv): the numbers that the folded light in EPIC-212422536.01_transit.svg is drawn with
- [EPIC-212422536.02_transit_folded_light.csv](EPIC-212422536.02_transit_folded_light.csv): the numbers that the folded light in EPIC-212422536.02_transit.svg is drawn with
- [EPIC-212422536.01_folded-light.csv](EPIC-212422536.01_folded-light.csv), [EPIC-212422536.01_transits.csv](EPIC-212422536.01_transits.csv): folded light curve and individual transits
- [EPIC-212422536.02_folded-light.csv](EPIC-212422536.02_folded-light.csv), [EPIC-212422536.02_transits.csv](EPIC-212422536.02_transits.csv): folded light curve and individual transits
- [EPIC-212422536_TIC-357447277_light-curve-files.csv](EPIC-212422536_TIC-357447277_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
