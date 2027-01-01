# Rules and full measurements: TOI-2101

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2101.01 |
|---|---|
| Period (days) | 9.075297 ± 0.000017 |
| Middle of a transit (BJD, TDB) | 2458690.4204 ± 0.0022 |
| Length of the transit (hours) | 3.589 ± 0.058 |
| Depth (parts per million) | 646 ± 25 |
| Radius (Earth radii) | 2.45 +0.12 −0.10 |
| Size of the orbit (AU) | 0.0858 ± 0.0021 |
| Equilibrium temperature, no reflection (K) | 924 ± 16 |
| Transits measured | 70 |
| Public TRICERATOPS alone (FPP) | FPP 2.4 %, NFPP below 0.0001 %; without 46 pixel-excluded neighbours FPP 2.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.75 % |
| With all additions (FPP) | 0.35 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-2101: 0.975 ± 0.045 solar radii, 1.019 ± 0.085 solar masses, 5689 ± 135 K, 177.09 ± 0.33 parsecs away, TESS magnitude 10.64, right ascension 266.13362, declination 54.09113 degrees (epoch 2000).

Names of this star: TOI-2101, TIC 165527918, Gaia DR3 and DR4 1416938611786587776, 2MASS J17443207+5405281, WISE J174432.08+540527.6, TYC 3889-01600-1, TYC 3889-1600-1, APASS 56276480, GSC 03889-01600, Gaia DR1 1416938607491353856, Gaia DR2 1416938611786587776, SDSS DR9 1237655746707259476, UCAC4 721-058188. Also written: TOI2101, TIC-165527918, TIC165527918.

Names of the planet: TOI-2101.01, TIC 165527918.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.35 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2101.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 72 transits of which at least half was watched, 70 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 28.1 times, with the measured noise; 40.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 27 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 18.4 per cent of searches, from 98 orbits (81 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.5e-06, from 34 sectors. The likeliest other one is 1416926856461086208, 30.7 arcsec away, with 7.8e-07; it would need an eclipse of 59.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.5e-06, from 34 sectors. The likeliest other one is 1416926856461086208, 30.7 arcsec away, with 7.8e-07; it would need an eclipse of 59.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.17 to 1.9 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0035 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00024 that the period is another one. The equation alone says 0.00012. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0039 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.45 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-17 (10.5281/zenodo.25322312) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-17 (10.5281/zenodo.25322312) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 21 sources before the first publication on 2026-12-17 (10.5281/zenodo.25322312) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 8 times in a row. It is left alone for 10 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2101.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2101_TIC-165527918.json](TOI-2101_TIC-165527918.json): machine-readable summary
- [TOI-2101.01_transit_folded_light.csv](TOI-2101.01_transit_folded_light.csv): the numbers that the folded light in TOI-2101.01_transit.svg is drawn with
- [TOI-2101.01_folded-light.csv](TOI-2101.01_folded-light.csv), [TOI-2101.01_transits.csv](TOI-2101.01_transits.csv): folded light curve and individual transits
- [TOI-2101_TIC-165527918_light-curve-files.csv](TOI-2101_TIC-165527918_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
