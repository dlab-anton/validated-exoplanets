# Rules and full measurements: TOI-761

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-761.02 |
|---|---|
| Period (days) | 1.8321183 +0.0000046 −0.0000060 |
| Middle of a transit (BJD, TDB) | 2458571.8235 +0.0056 −0.0039 |
| Length of the transit (hours) | 1.602 ± 0.072 |
| Depth (parts per million) | 352 ± 38 |
| Radius (Earth radii) | 1.191 ± 0.088 |
| Size of the orbit (AU) | 0.02499 ± 0.00043 |
| Equilibrium temperature, no reflection (K) | 985 ± 14 |
| Transits measured | 75 |
| Public TRICERATOPS alone (FPP) | FPP 4.5 %, NFPP 1.3 %; without 101 pixel-excluded neighbours FPP 3.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.63 % |
| With all additions (FPP) | 0.42 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-761: 0.639 ± 0.027 solar radii, 0.619 ± 0.031 solar masses, 4038 ± 97 K, 66.636 ± 0.053 parsecs away, TESS magnitude 10.92, right ascension 179.26361, declination -38.10472 degrees (epoch 2000).

Names of this star: TOI-761, TIC 165317334, Gaia DR3 and DR4 3460168250866990848, 2MASS J11570326-3806169, WISE J115703.16-380617.1, APASS 18396429, Gaia DR2 3460168250866990848, UCAC4 260-058630. Also written: TOI761, TIC-165317334, TIC165317334.

Names of the planet: TOI-761.02, TIC 165317334.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.42 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-761.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 76 transits of which at least half was watched, 75 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.0 times, with the measured noise; 12.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.0 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 1.9 minutes earlier than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 92.8 per cent of searches, from 81 orbits (73 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9997, all other stars together 0.00028, from 6 sectors. The likeliest other one is 3460168285228340864, 19.1 arcsec away, with 0.00013; it would need an eclipse of 1.41 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9997, all other stars together 0.00028, from 6 sectors. The likeliest other one is 3460168285228340864, 19.1 arcsec away, with 0.00013; it would need an eclipse of 1.41 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.076 to 5.1 g/cm3, and this one has 3.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0042 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00055 that the period is another one. The equation alone says 3.9e-10. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0044 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.19 Earth radii, with its error up to 1.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but the auto-fpp catalogue doubts it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-761.02: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-761_TIC-165317334.json](TOI-761_TIC-165317334.json): machine-readable summary
- [TOI-761.02_folded-light.csv](TOI-761.02_folded-light.csv), [TOI-761.02_transits.csv](TOI-761.02_transits.csv): folded light curve and individual transits
- [TOI-761_TIC-165317334_light-curve-files.csv](TOI-761_TIC-165317334_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ec5abc8efd5e/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-29: initial statistical validation of 1 planet. Earlier versions remain in the repository log and under their Zenodo DOIs.
