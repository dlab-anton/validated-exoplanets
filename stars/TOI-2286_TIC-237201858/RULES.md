# Rules and full measurements: TOI-2286

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2286.01 |
|---|---|
| Period (days) | 179.40392 ± 0.00084 |
| Middle of a transit (BJD, TDB) | 2458811.5046 ± 0.0056 |
| Length of the transit (hours) | 10.87 +0.23 −0.17 |
| Depth (parts per million) | 682 ± 49 |
| Radius (Earth radii) | 4.05 ± 0.26 |
| Size of the orbit (AU) | 0.695 ± 0.019 |
| Equilibrium temperature, no reflection (K) | 472 ± 13 |
| Transits measured | 4 |
| Public TRICERATOPS alone (FPP) | FPP 1.1 %, NFPP 0.0004 %; without 68 pixel-excluded neighbours FPP 1.1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.39 % |
| With all additions (FPP) | 0.2 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-2286: 1.481 ± 0.070 solar radii, 1.38 ± 0.12 solar masses, 6705 ± 235 K, 233.19 ± 0.58 parsecs away, TESS magnitude 9.85, right ascension 292.82354, declination 72.53826 degrees (epoch 2000).

Names of this star: TOI-2286, TIC 237201858, Gaia DR3 and DR4 2263999689766075520, 2MASS J19311761+7232177, WISE J193117.60+723217.9, TYC 4452-00759-1, TYC 4452-759-1, APASS 60307073, Gaia DR2 2263999689766075520, UCAC4 813-026254. Also written: TOI2286, TIC-237201858, TIC237201858.

Names of the planet: TOI-2286.01, TIC 237201858.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.2 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2286.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.3 times, with the measured noise; 27.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | 0 orbits cover enough of the phase, too few to ask whether a dip comes back, so only its strength counts: the strongest dip outside the transits has 3.5 sigma, the limit is 5 (7 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.04, permutation p 0.52 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.3e-05, from 4 sectors. The likeliest other one is 2263999689766076672, 25.8 arcsec away, with 2.1e-05; it would need an eclipse of 61.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.3e-05, from 4 sectors. The likeliest other one is 2263999689766076672, 25.8 arcsec away, with 2.1e-05; it would need an eclipse of 61.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.17 to 1.4 g/cm3, and this one has 0.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.002 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00034 that the period is another one. The equation alone says 1.8e-05. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0028 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.05 Earth radii, with its error up to 4.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.696774 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 72 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2286.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2286_TIC-237201858.json](TOI-2286_TIC-237201858.json): machine-readable summary
- [TOI-2286.01_transit_folded_light.csv](TOI-2286.01_transit_folded_light.csv): the numbers that the folded light in TOI-2286.01_transit.svg is drawn with
- [TOI-2286.01_folded-light.csv](TOI-2286.01_folded-light.csv), [TOI-2286.01_transits.csv](TOI-2286.01_transits.csv): folded light curve and individual transits
- [TOI-2286_TIC-237201858_light-curve-files.csv](TOI-2286_TIC-237201858_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
