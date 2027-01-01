# Rules and full measurements: TOI-6257

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6257.01 | TOI-6257.02 |
|---|---|---|
| Period (days) | 6.545224 +0.000019 −0.000013 | 3.0464751 +0.0000070 −0.0000082 |
| Middle of a transit (BJD, TDB) | 2458684.7774 +0.0025 −0.0032 | 2458684.2543 ± 0.0025 |
| Length of the transit (hours) | 4.026 ± 0.083 | 3.245 ± 0.076 |
| Depth (parts per million) | 401 ± 21 | 254 ± 15 |
| Radius (Earth radii) | 2.71 ± 0.15 | 2.18 ± 0.10 |
| Size of the orbit (AU) | 0.0741 ± 0.0018 | 0.0442 ± 0.0011 |
| Equilibrium temperature, no reflection (K) | 1295 ± 24 | 1676 ± 31 |
| Transits measured | 81 | 202 |
| Public TRICERATOPS alone (FPP) | FPP 1.2 %, NFPP 0.12 %; without 62 pixel-excluded neighbours FPP 1.1 %, NFPP below 0.0001 % | FPP 2.7 %, NFPP 0.15 %; without 62 pixel-excluded neighbours FPP 2.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.41 % | 0.98 % |
| With all additions (FPP) | 0.24 % | 0.56 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-6257: 1.331 ± 0.061 solar radii, 1.25 ± 0.10 solar masses, 6338 ± 155 K, 288.61 ± 0.89 parsecs away, TESS magnitude 10.67, right ascension 293.32311, declination 76.92156 degrees (epoch 2000).

Names of this star: TOI-6257, TIC 237204346, Gaia DR3 and DR4 2289861989958240384, 2MASS J19331754+7655176, WISE J193317.59+765517.9, TYC 4588-00047-1, TYC 4588-47-1, APASS 60615722, Gaia DR2 2289861989958240384, SDSS DR9 1237663271481376786, UCAC4 835-016749. Also written: TOI6257, TIC-237204346, TIC237204346.

Names of the planets: TOI-6257.01, TIC 237204346.01; TOI-6257.02, TIC 237204346.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.24 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.56 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6257.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 95 transits of which at least half was watched, 81 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 19.3 times, with the measured noise; 27.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 16 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.0 minutes earlier than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 1.5 per cent of searches, from 127 orbits (78 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.01, permutation p 0.47 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9989, all other stars together 0.0011, from 34 sectors. The likeliest other one is 2289861985663068160, 5.8 arcsec away, with 0.001; it would need an eclipse of 16.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9989, all other stars together 0.0011, from 34 sectors. The likeliest other one is 2289861985663068160, 5.8 arcsec away, with 0.001; it would need an eclipse of 16.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.073 to 0.98 g/cm3, and this one has 0.75 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0024 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00014 that the period is another one. The equation alone says 7.5e-91. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0025 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.71 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95. El-Badry et al. (2021) list another star, 6 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-19 (10.5281/zenodo.25440297) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.778287 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 21 sources before the first publication on 2026-12-19 (10.5281/zenodo.25440297) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 10 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

**TOI-6257.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 223 transits of which at least half was watched, 202 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 18.1 times, with the measured noise; 24.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 15 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 90.8 per cent of searches, from 244 orbits (206 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.37, permutation p 0.98 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9981, all other stars together 0.0019, from 34 sectors. The likeliest other one is 2289861985663068160, 5.8 arcsec away, with 0.0018; it would need an eclipse of 10.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9981, all other stars together 0.0019, from 34 sectors. The likeliest other one is 2289861985663068160, 5.8 arcsec away, with 0.0018; it would need an eclipse of 10.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.035 to 0.86 g/cm3, and this one has 0.75 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0056 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00034 that the period is another one. The equation alone says 2.5e-77. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0058 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.18 Earth radii, with its error up to 2.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95. El-Badry et al. (2021) list another star, 6 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-19 (10.5281/zenodo.25440297) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-19 (10.5281/zenodo.25440297) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 21 sources before the first publication on 2026-12-19 (10.5281/zenodo.25440297) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 10 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6257.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-6257.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6257_TIC-237204346.json](TOI-6257_TIC-237204346.json): machine-readable summary
- [TOI-6257.01_transit_folded_light.csv](TOI-6257.01_transit_folded_light.csv): the numbers that the folded light in TOI-6257.01_transit.svg is drawn with
- [TOI-6257.02_transit_folded_light.csv](TOI-6257.02_transit_folded_light.csv): the numbers that the folded light in TOI-6257.02_transit.svg is drawn with
- [TOI-6257.01_folded-light.csv](TOI-6257.01_folded-light.csv), [TOI-6257.01_transits.csv](TOI-6257.01_transits.csv): folded light curve and individual transits
- [TOI-6257.02_folded-light.csv](TOI-6257.02_folded-light.csv), [TOI-6257.02_transits.csv](TOI-6257.02_transits.csv): folded light curve and individual transits
- [TOI-6257_TIC-237204346_light-curve-files.csv](TOI-6257_TIC-237204346_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
