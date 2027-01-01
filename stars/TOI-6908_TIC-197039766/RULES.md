# Rules and full measurements: TOI-6908

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6908.01 |
|---|---|
| Period (days) | 3.7119913 ± 0.0000078 |
| Middle of a transit (BJD, TDB) | 2458844.9548 ± 0.0027 |
| Length of the transit (hours) | 3.116 ± 0.058 |
| Depth (parts per million) | 1608 ± 93 |
| Radius (Earth radii) | 4.71 +0.27 −0.23 |
| Size of the orbit (AU) | 0.0487 ± 0.0010 |
| Equilibrium temperature, no reflection (K) | 1320 ± 24 |
| Transits measured | 15 |
| Public TRICERATOPS alone (FPP) | FPP 1.9 %, NFPP 0.71 %; without 141 pixel-excluded neighbours FPP 1.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.44 % |
| With all additions (FPP) | 0.22 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6908: 1.173 ± 0.057 solar radii, 1.106 ± 0.080 solar masses, 5573 ± 148 K, 263.09 ± 0.84 parsecs away, TESS magnitude 11.22, right ascension 95.68955, declination 36.59814 degrees (epoch 2000).

Names of this star: TOI-6908, TIC 197039766, Gaia DR3 and DR4 954872110092930304, Gaia DR3 954872114388739840, 2MASS J06224549+3635533, WISE J062245.50+363553.1, APASS 51121515, Gaia DR2 954872110092930304, SDSS DR9 1237673706645029294, UCAC4 633-034538. Also written: TOI6908, TIC-197039766, TIC197039766.

Names of the planet: TOI-6908.01, TIC 197039766.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.22 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6908.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 15 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 18.3 times, with the measured noise; 26.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 88.1 per cent of searches, from 18 orbits (15 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | 28 neighbours excluded, 1 not, 1 could not be tested; the odds count those that are left, and give them 2.3e-05 (2.3e-05 with the neighbours' light counted right, the larger of the two; 6.2e-08 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 8.76 arcsec, 1.5 sigma; a pixel is 19.7 arcsec wide. Single sectors scatter 2.2 times wider than their errors, which is counted | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.19 to 1.3 g/cm3, and this one has 0.97 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 7.6e-42. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 2.3e-05 with the neighbours' light counted right (the larger of the two; 6.2e-08 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.71 Earth radii, with its error up to 5.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 62 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6908.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6908_TIC-197039766.json](TOI-6908_TIC-197039766.json): machine-readable summary
- [TOI-6908.01_transit_folded_light.csv](TOI-6908.01_transit_folded_light.csv): the numbers that the folded light in TOI-6908.01_transit.svg is drawn with
- [TOI-6908.01_folded-light.csv](TOI-6908.01_folded-light.csv), [TOI-6908.01_transits.csv](TOI-6908.01_transits.csv): folded light curve and individual transits
- [TOI-6908_TIC-197039766_light-curve-files.csv](TOI-6908_TIC-197039766_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
