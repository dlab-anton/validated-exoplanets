# Rules and full measurements: TOI-6256

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6256.01 |
|---|---|
| Period (days) | 7.992539 ± 0.000023 |
| Middle of a transit (BJD, TDB) | 2458794.9549 ± 0.0037 |
| Length of the transit (hours) | 4.883 +0.083 −0.098 |
| Depth (parts per million) | 515 ± 29 |
| Radius (Earth radii) | 3.17 ± 0.13 |
| Size of the orbit (AU) | 0.0809 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 1174 ± 24 |
| Transits measured | 28 |
| Public TRICERATOPS alone (FPP) | FPP 0.69 %, NFPP 0.02 %; without 126 pixel-excluded neighbours FPP 0.67 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.22 % |
| With all additions (FPP) | 0.12 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6256: 1.309 ± 0.062 solar radii, 1.174 ± 0.097 solar masses, 6047 ± 163 K, 214.27 ± 0.47 parsecs away, TESS magnitude 10.26, right ascension 359.93241, declination 77.80368 degrees (epoch 2000).

Names of this star: TOI-6256, TIC 373017793, Gaia DR3 and DR4 2233710549604528768, 2MASS J23594378+7748132, WISE J235943.87+774813.3, TYC 4606-00066-1, TYC 4606-66-1, APASS 60662631, Gaia DR2 2233710549604528768, UCAC4 840-021513. Also written: TOI6256, TIC-373017793, TIC373017793.

Names of the planet: TOI-6256.01, TIC 373017793.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.12 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6256.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 30 transits of which at least half was watched, 28 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 19.7 times, with the measured noise; 27.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 11 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.0 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.0 minutes later than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 91.9 per cent of searches, from 41 orbits (32 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.18, permutation p 0.1 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9988, all other stars together 0.0012, from 12 sectors. The likeliest other one is 2233710618324005248, 8.6 arcsec away, with 0.0011; it would need an eclipse of 24.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9988, all other stars together 0.0012, from 12 sectors. The likeliest other one is 2233710618324005248, 8.6 arcsec away, with 0.0011; it would need an eclipse of 24.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.075 to 0.64 g/cm3, and this one has 0.74. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00021 that the period is another one. The equation alone says 3.8e-59. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 9.4e-68 with the neighbours' light counted right (the larger of the two; 1.8e-70 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.17 Earth radii, with its error up to 3.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98. El-Badry et al. (2021) list another star, 107 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.884348 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 65 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6256.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6256_TIC-373017793.json](TOI-6256_TIC-373017793.json): machine-readable summary
- [TOI-6256.01_transit_folded_light.csv](TOI-6256.01_transit_folded_light.csv): the numbers that the folded light in TOI-6256.01_transit.svg is drawn with
- [TOI-6256.01_folded-light.csv](TOI-6256.01_folded-light.csv), [TOI-6256.01_transits.csv](TOI-6256.01_transits.csv): folded light curve and individual transits
- [TOI-6256_TIC-373017793_light-curve-files.csv](TOI-6256_TIC-373017793_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
