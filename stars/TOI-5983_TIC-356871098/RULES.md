# Rules and full measurements: TOI-5983

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5983.01 |
|---|---|
| Period (days) | 1.02717570 ± 0.00000075 |
| Middle of a transit (BJD, TDB) | 2458683.8194 ± 0.0010 |
| Length of the transit (hours) | 0.948 +0.030 −0.024 |
| Depth (parts per million) | 728 ± 46 |
| Radius (Earth radii) | 1.085 ± 0.069 |
| Size of the orbit (AU) | 0.01460 ± 0.00025 |
| Equilibrium temperature, no reflection (K) | 858 ± 13 |
| Transits measured | 855 |
| Public TRICERATOPS alone (FPP) | FPP 4.5 %, NFPP 0.00056 %; without 53 pixel-excluded neighbours FPP 4.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.72 % |
| With all additions (FPP) | 0.59 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5983: 0.400 ± 0.018 solar radii, 0.392 ± 0.020 solar masses, 3397 ± 81 K, 66.032 ± 0.057 parsecs away, TESS magnitude 12.79, right ascension 276.05259, declination 66.93571 degrees (epoch 2000.0).

Names of this star: TOI-5983, TIC 356871098, Gaia DR3 and DR4 2257284285062657280, 2MASS J18241261+6656084, WISE J182412.72+665608.1, APASS 59643988, Gaia DR2 2257284285062657280, UCAC4 785-028219. Also written: TOI5983, TIC-356871098, TIC356871098.

Names of the planet: TOI-5983.01, TIC 356871098.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.59 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5983.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 859 transits of which at least half was watched, 855 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 17.3 times, with the measured noise; 21.6 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 14 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 80.8 per cent of searches, from 904 orbits (854 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9977, all other stars together 0.0023, from 40 sectors. The likeliest other one is 2257284285061247360, 5.8 arcsec away, with 0.0022; it would need an eclipse of 30.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9977, all other stars together 0.0023, from 40 sectors. The likeliest other one is 2257284285061247360, 5.8 arcsec away, with 0.0022; it would need an eclipse of 30.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 1.2 to 12 g/cm3, and this one has 8.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 7.6e-56. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0061 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.08 Earth radii, with its error up to 1.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.08, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 56 times in a row. It is left alone for 15 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5983.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5983_TIC-356871098.json](TOI-5983_TIC-356871098.json): machine-readable summary
- [TOI-5983.01_transit_folded_light.csv](TOI-5983.01_transit_folded_light.csv): the numbers that the folded light in TOI-5983.01_transit.svg is drawn with
- [TOI-5983.01_folded-light.csv](TOI-5983.01_folded-light.csv), [TOI-5983.01_transits.csv](TOI-5983.01_transits.csv): folded light curve and individual transits
- [TOI-5983_TIC-356871098_light-curve-files.csv](TOI-5983_TIC-356871098_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
