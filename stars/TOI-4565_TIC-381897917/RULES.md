# Rules and full measurements: TOI-4565

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4565.01 |
|---|---|
| Period (days) | 19.785925 ± 0.000022 |
| Middle of a transit (BJD, TDB) | 2458676.6097 ± 0.0017 |
| Length of the transit (hours) | 2.739 ± 0.053 |
| Depth (parts per million) | 1800 ± 89 |
| Radius (Earth radii) | 2.33 ± 0.13 |
| Size of the orbit (AU) | 0.1157 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 380.0 ± 5.4 |
| Transits measured | 7 |
| Public TRICERATOPS alone (FPP) | FPP 5.5 %, NFPP below 0.0001 %; without 867 pixel-excluded neighbours FPP 5.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.74 % |
| With all additions (FPP) | 0.6 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4565: 0.531 ± 0.023 solar radii, 0.527 ± 0.027 solar masses, 3682 ± 88 K, 33.169 ± 0.015 parsecs away, TESS magnitude 10.32, right ascension 270.10782, declination -48.47302 degrees (epoch 2000).

Names of this star: TOI-4565, TIC 381897917, Gaia DR3 and DR4 6707338142848692096, 2MASS J18002587-4828229, APASS 24242075, Gaia DR2 6707338142848692096, UCAC4 208-168267. Also written: TOI4565, TIC-381897917, TIC381897917.

Names of the planet: TOI-4565.01, TIC 381897917.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.6 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4565.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 22.0 times, with the measured noise; 33.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 7.2 minutes earlier than halfway between the odd ones, 1.5 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 97.5 per cent of searches, from 7 orbits (6 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.24, permutation p 0.88 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9997, all other stars together 0.00029, from 5 sectors. The likeliest other one is 6707338142848694272, 6.6 arcsec away, with 0.00028; it would need an eclipse of 34.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9997, all other stars together 0.00029, from 5 sectors. The likeliest other one is 6707338142848694272, 6.6 arcsec away, with 0.00028; it would need an eclipse of 34.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 1.8 to 10 g/cm3, and this one has 5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.006 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00016 that the period is another one. The equation alone says 7.3e-23. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0066 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 2.3e-09 with the neighbours' light counted right (the larger of the two; 9e-12 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.33 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4565.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4565_TIC-381897917.json](TOI-4565_TIC-381897917.json): machine-readable summary
- [TOI-4565.01_transit_folded_light.csv](TOI-4565.01_transit_folded_light.csv): the numbers that the folded light in TOI-4565.01_transit.svg is drawn with
- [TOI-4565.01_folded-light.csv](TOI-4565.01_folded-light.csv), [TOI-4565.01_transits.csv](TOI-4565.01_transits.csv): folded light curve and individual transits
- [TOI-4565_TIC-381897917_light-curve-files.csv](TOI-4565_TIC-381897917_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
