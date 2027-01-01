# Rules and full measurements: TOI-4318

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4318.01 |
|---|---|
| Period (days) | 1.134361 +0.000010 −0.000014 |
| Middle of a transit (BJD, TDB) | 2458439.2595 +0.0098 −0.0049 |
| Length of the transit (hours) | 1.60 ± 0.11 |
| Depth (parts per million) | 293 ± 37 |
| Radius (Earth radii) | 1.46 ± 0.11 |
| Size of the orbit (AU) | 0.02095 ± 0.00062 |
| Equilibrium temperature, no reflection (K) | 1699 ± 45 |
| Transits measured | 41 |
| Public TRICERATOPS alone (FPP) | FPP 11 %, NFPP 1.6 %; without 19 pixel-excluded neighbours FPP 9.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.8 % |
| With all additions (FPP) | 1.4 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4318: 0.834 ± 0.039 solar radii, 0.971 ± 0.091 solar masses, 5587 ± 190 K, 120.39 ± 0.19 parsecs away, TESS magnitude 10.37, right ascension 59.77173, declination 6.92460 degrees (epoch 2000).

Names of this star: TOI-4318, TIC 311130133, Gaia DR3 and DR4 3298069107012013056, 2MASS J03590521+0655285, WISE J035905.23+065528.2, TYC 0072-00435-1, TYC 72-435-1, APASS 38351884, Gaia DR2 3298069107012013056, UCAC4 485-005901. Also written: TOI4318, TIC-311130133, TIC311130133.

Names of the planet: TOI-4318.01, TIC 311130133.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.4 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4318.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 41 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 8.5 times, with the measured noise; 10.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | does not hold | the even ones come 26.8 minutes later than halfway between the odd ones, 3.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 53.0 per cent of searches, from 44 orbits (44 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.5e-05, from 2 sectors. The likeliest other one is 3298068797774368128, 38.8 arcsec away, with 1.9e-05; it would need an eclipse of 3.34 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.5e-05, from 2 sectors. The likeliest other one is 3298068797774368128, 38.8 arcsec away, with 1.9e-05; it would need an eclipse of 3.34 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.038 to 3 g/cm3, and this one has 2.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0017 that the period is another one. The equation alone says 1.5e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.46 Earth radii, with its error up to 1.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 68 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4318.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4318_TIC-311130133.json](TOI-4318_TIC-311130133.json): machine-readable summary
- [TOI-4318.01_transit_folded_light.csv](TOI-4318.01_transit_folded_light.csv): the numbers that the folded light in TOI-4318.01_transit.svg is drawn with
- [TOI-4318.01_folded-light.csv](TOI-4318.01_folded-light.csv), [TOI-4318.01_transits.csv](TOI-4318.01_transits.csv): folded light curve and individual transits
- [TOI-4318_TIC-311130133_light-curve-files.csv](TOI-4318_TIC-311130133_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
