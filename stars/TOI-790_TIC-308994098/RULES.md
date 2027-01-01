# Rules and full measurements: TOI-790

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-790.02 |
|---|---|
| Period (days) | 41.01752 +0.00013 −0.00015 |
| Middle of a transit (BJD, TDB) | 2458345.4391 +0.0048 −0.0036 |
| Length of the transit (hours) | 7.99 ± 0.14 |
| Depth (parts per million) | 264 ± 23 |
| Radius (Earth radii) | 2.47 ± 0.15 |
| Size of the orbit (AU) | 0.2603 ± 0.0061 |
| Equilibrium temperature, no reflection (K) | 776 ± 14 |
| Transits measured | 15 |
| Public TRICERATOPS alone (FPP) | FPP 1.2 %, NFPP 0.0073 %; without 176 pixel-excluded neighbours FPP 1.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.36 % |
| With all additions (FPP) | 0.18 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-790: 1.476 ± 0.070 solar radii, 1.39 ± 0.11 solar masses, 6752 ± 167 K, 166.09 ± 0.29 parsecs away, TESS magnitude 8.99, right ascension 123.39802, declination -64.09111 degrees (epoch 2000).

Names of this star: TOI-790, TIC 308994098, Gaia DR3 and DR4 5277235112690260864, 2MASS J08133552-6405280, WISE J081335.47-640527.4, TYC 8932-01862-1, TYC 8932-1862-1, APASS 29970678, Gaia DR2 5277235112690260864, UCAC4 130-013658. Also written: TOI790, TIC-308994098, TIC308994098.

Names of the planet: TOI-790.02, TIC 308994098.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.18 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-790.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 16 transits of which at least half was watched, 15 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 12.1 times, with the measured noise; 25.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes earlier than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 21.5 per cent of searches, from 20 orbits (10 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9991, all other stars together 0.00086, from 15 sectors. The likeliest other one is 5277235116988022400, 6.3 arcsec away, with 0.00086; it would need an eclipse of 21.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9991, all other stars together 0.00086, from 15 sectors. The likeliest other one is 5277235116988022400, 6.3 arcsec away, with 0.00086; it would need an eclipse of 21.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.058 to 0.75 g/cm3, and this one has 0.61 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00045 that the period is another one. The equation alone says 5.5e-31. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0021 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 4.4e-06 with the neighbours' light counted right (the larger of the two; 4.1e-09 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.47 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-16 (10.5281/zenodo.25309209) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-16 (10.5281/zenodo.25309209) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 15 sources before the first publication on 2026-12-16 (10.5281/zenodo.25309209) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-790.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-790_TIC-308994098.json](TOI-790_TIC-308994098.json): machine-readable summary
- [TOI-790.02_transit_folded_light.csv](TOI-790.02_transit_folded_light.csv): the numbers that the folded light in TOI-790.02_transit.svg is drawn with
- [TOI-790.02_folded-light.csv](TOI-790.02_folded-light.csv), [TOI-790.02_transits.csv](TOI-790.02_transits.csv): folded light curve and individual transits
- [TOI-790_TIC-308994098_light-curve-files.csv](TOI-790_TIC-308994098_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
