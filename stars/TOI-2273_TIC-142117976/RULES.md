# Rules and full measurements: TOI-2273

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2273.01 |
|---|---|
| Period (days) | 46.55185 +0.00033 −0.00027 |
| Middle of a transit (BJD, TDB) | 2458845.7389 +0.0051 −0.0091 |
| Length of the transit (hours) | 7.36 +0.21 −0.16 |
| Depth (parts per million) | 352 ± 26 |
| Radius (Earth radii) | 2.32 ± 0.11 |
| Size of the orbit (AU) | 0.2705 ± 0.0065 |
| Equilibrium temperature, no reflection (K) | 651 ± 12 |
| Transits measured | 6 |
| Public TRICERATOPS alone (FPP) | FPP 2.4 %, NFPP 0.00026 %; without 56 pixel-excluded neighbours FPP 2.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.55 % |
| With all additions (FPP) | 0.28 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-2273: 1.184 ± 0.054 solar radii, 1.25 ± 0.10 solar masses, 6452 ± 160 K, 109.51 ± 0.13 parsecs away, TESS magnitude 8.76, right ascension 81.23935, declination 79.74977 degrees (epoch 2000).

Names of this star: TOI-2273, TIC 142117976, Gaia DR3 and DR4 553717633458545920, 2MASS J05245742+7944592, WISE J052457.60+794458.1, TYC 4532-01235-1, TYC 4532-1235-1, APASS 60688069, Gaia DR2 553717633458545920, UCAC4 849-006200. Also written: TOI2273, TIC-142117976, TIC142117976.

Names of the planet: TOI-2273.01, TIC 142117976.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.28 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2273.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 8 transits of which at least half was watched, 6 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.3 times, with the measured noise; 24.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 23.1 minutes earlier than halfway between the odd ones, 1.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 97.2 per cent of searches, from 9 orbits (4 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 5.1e-10, from 6 sectors. The likeliest other one is 553717633458547456, 52.0 arcsec away, with 5.1e-10; it would need an eclipse of 23 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 5.1e-10, from 6 sectors. The likeliest other one is 553717633458547456, 52.0 arcsec away, with 5.1e-10; it would need an eclipse of 23 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.03 to 1.1 g/cm3, and this one has 1.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0028 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00027 that the period is another one. The equation alone says 9.8e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.32 Earth radii, with its error up to 2.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 57 times in a row. It is left alone for 8 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2273.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2273_TIC-142117976.json](TOI-2273_TIC-142117976.json): machine-readable summary
- [TOI-2273.01_transit_folded_light.csv](TOI-2273.01_transit_folded_light.csv): the numbers that the folded light in TOI-2273.01_transit.svg is drawn with
- [TOI-2273.01_folded-light.csv](TOI-2273.01_folded-light.csv), [TOI-2273.01_transits.csv](TOI-2273.01_transits.csv): folded light curve and individual transits
- [TOI-2273_TIC-142117976_light-curve-files.csv](TOI-2273_TIC-142117976_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
