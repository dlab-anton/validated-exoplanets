# Rules and full measurements: TOI-6710

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6710.01 | TOI-6710.02 |
|---|---|---|
| Period (days) | 2.0671156 +0.0000024 −0.0000034 | 34.15824 +0.00018 −0.00010 |
| Middle of a transit (BJD, TDB) | 2458491.7078 +0.0025 −0.0016 | 2458513.3335 +0.0041 −0.0065 |
| Length of the transit (hours) | 1.815 ± 0.060 | 4.21 +0.13 −0.21 |
| Depth (parts per million) | 355 ± 26 | 1456 ± 89 |
| Radius (Earth radii) | 1.409 ± 0.076 | 2.83 ± 0.19 |
| Size of the orbit (AU) | 0.03010 ± 0.00079 | 0.1974 ± 0.0055 |
| Equilibrium temperature, no reflection (K) | 1245 ± 25 | 486.2 ± 9.9 |
| Transits measured | 87 | 3 |
| Public TRICERATOPS alone (FPP) | FPP 7.7 %, NFPP 1.2 %; without 512 pixel-excluded neighbours FPP 6.6 %, NFPP below 0.0001 % | FPP 0.98 %, NFPP 0.0022 %; without 514 pixel-excluded neighbours FPP 0.98 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.7 % | 0.17 % |
| With all additions (FPP) | 1.2 % | 0.14 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-6710: 0.737 ± 0.035 solar radii, 0.869 ± 0.079 solar masses, 5224 ± 138 K, 74.797 ± 0.060 parsecs away, TESS magnitude 9.74, right ascension 118.91624, declination -43.35662 degrees (epoch 2000).

Names of this star: TOI-6710, TIC 143842198, Gaia DR3 and DR4 5532298102112804480, 2MASS J07553989-4321238, WISE J075539.89-432124.0, TYC 7658-01261-1, TYC 7658-1261-1, APASS 20090915, Gaia DR2 5532298102112804480, UCAC4 234-020095. Also written: TOI6710, TIC-143842198, TIC143842198.

Names of the planets: TOI-6710.01, TIC 143842198.01; TOI-6710.02, TIC 143842198.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.2 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.14 % | the same |
| without any one of the 22 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6710.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 88 transits of which at least half was watched, 87 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.4 times, with the measured noise; 24.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 94.4 per cent of searches, from 94 orbits (88 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9953, all other stars together 0.0047, from 8 sectors. The likeliest other one is 5532298106414239744, 8.2 arcsec away, with 0.0014; it would need an eclipse of 6.22 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9953, all other stars together 0.0047, from 8 sectors. The likeliest other one is 5532298106414239744, 8.2 arcsec away, with 0.0014; it would need an eclipse of 6.22 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.11 to 3.4 g/cm3, and this one has 3.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00031 that the period is another one. The equation alone says 1.5e-45. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0.00014 with the neighbours' light counted right (the larger of the two; 7.7e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.41 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-6710.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits of which at least half was watched, 3 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.4 times, with the measured noise; 27.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.0 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 23.4 per cent of searches, from 8 orbits (3 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9979, all other stars together 0.0021, from 3 sectors. The likeliest other one is 5532298106414239744, 8.2 arcsec away, with 0.0019; it would need an eclipse of 23.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9979, all other stars together 0.0021, from 3 sectors. The likeliest other one is 5532298106414239744, 8.2 arcsec away, with 0.0019; it would need an eclipse of 23.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.6 to 5.4 g/cm3, and this one has 3.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00023 that the period is another one. The equation alone says 1.1e-16. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0016 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 7e-09 with the neighbours' light counted right (the larger of the two; 3.9e-11 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.83 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6710.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-6710.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6710_TIC-143842198.json](TOI-6710_TIC-143842198.json): machine-readable summary
- [TOI-6710.01_transit_folded_light.csv](TOI-6710.01_transit_folded_light.csv): the numbers that the folded light in TOI-6710.01_transit.svg is drawn with
- [TOI-6710.02_transit_folded_light.csv](TOI-6710.02_transit_folded_light.csv): the numbers that the folded light in TOI-6710.02_transit.svg is drawn with
- [TOI-6710.01_folded-light.csv](TOI-6710.01_folded-light.csv), [TOI-6710.01_transits.csv](TOI-6710.01_transits.csv): folded light curve and individual transits
- [TOI-6710.02_folded-light.csv](TOI-6710.02_folded-light.csv), [TOI-6710.02_transits.csv](TOI-6710.02_transits.csv): folded light curve and individual transits
- [TOI-6710_TIC-143842198_light-curve-files.csv](TOI-6710_TIC-143842198_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
