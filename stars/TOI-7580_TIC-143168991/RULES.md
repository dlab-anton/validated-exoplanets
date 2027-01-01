# Rules and full measurements: TOI-7580

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7580.02 | TOI-7580.03 |
|---|---|---|
| Period (days) | 5.928535 ± 0.000014 | 12.297157 ± 0.000018 |
| Middle of a transit (BJD, TDB) | 2458471.9299 ± 0.0049 | 2458479.4650 ± 0.0034 |
| Length of the transit (hours) | 2.53 ± 0.12 | 3.175 ± 0.070 |
| Depth (parts per million) | 1112 ± 82 | 2064 ± 130 |
| Radius (Earth radii) | 2.24 ± 0.12 | 3.01 ± 0.16 |
| Size of the orbit (AU) | 0.0573 ± 0.0013 | 0.0936 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 775 ± 16 | 606 ± 12 |
| Transits measured | 15 | 5 |
| Public TRICERATOPS alone (FPP) | FPP 3.4 %, NFPP 0.7 %; without 73 pixel-excluded neighbours FPP 2.7 %, NFPP below 0.0001 % | FPP 1.8 %, NFPP 0.071 %; without 73 pixel-excluded neighbours FPP 1.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.72 % | 0.53 % |
| With all additions (FPP) | 0.48 % | 0.098 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-7580: 0.660 ± 0.033 solar radii, 0.731 ± 0.054 solar masses, 4738 ± 108 K, 109.49 ± 0.12 parsecs away, TESS magnitude 11.18, right ascension 89.90019, declination -30.13288 degrees (epoch 2000.0).

Names of this star: TOI-7580, TIC 143168991, Gaia DR3 and DR4 2891308525527988736, 2MASS J05593604-3007582, WISE J055936.03-300758.7, APASS 15163891, DENIS J055936.0-300758, GALAH 161212002601177, Gaia DR2 2891308525527988736, RAVE J055936.0-300758, RAVE J055936.1-300758, UCAC4 300-009194, USNO-B1.0 0598-00067829. Also written: TOI7580, TIC-143168991, TIC143168991.

Names of the planets: TOI-7580.02, TIC 143168991.02; TOI-7580.03, TIC 143168991.03.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.48 % | the same |
| without any one of the 23 rules | | the same |

**Signal 03: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.098 % | the same |
| without any one of the 22 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7580.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 18 transits of which at least half was watched, 15 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.2 times, with the measured noise; 20.6 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 23.8 per cent of searches, from 26 orbits (17 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | 14 neighbours excluded, 1 not, 0 could not be tested; the odds count those that are left, and give them 1.4e-17 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 6.26 arcsec, 1.4 sigma; a pixel is 19.6 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.071 to 3.5 g/cm3, and this one has 3.6. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0048 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0003 that the period is another one. The equation alone says 1.9e-37. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0051 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 1.4e-17 with the neighbours' light counted right (the larger of the two; 1.8e-20 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.24 Earth radii, with its error up to 2.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-7580.03: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 5 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.7 times, with the measured noise; 25.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best, and each transit has a time of its own | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 7.2 per cent of searches, from 15 orbits (1 orbit at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.0002, from 3 sectors. The likeliest other one is 2891308525527118592, 6.4 arcsec away, with 0.00012; it would need an eclipse of 104 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.0002, from 3 sectors. The likeliest other one is 2891308525527118592, 6.4 arcsec away, with 0.00012; it would need an eclipse of 104 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.45 to 3.9 g/cm3, and this one has 3.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00098 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00018 that the period is another one. The equation alone says 1.8e-34. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.01 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7580.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7580.03: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7580_TIC-143168991.json](TOI-7580_TIC-143168991.json): machine-readable summary
- [TOI-7580.02_transit_folded_light.csv](TOI-7580.02_transit_folded_light.csv): the numbers that the folded light in TOI-7580.02_transit.svg is drawn with
- [TOI-7580.03_transit_folded_light.csv](TOI-7580.03_transit_folded_light.csv): the numbers that the folded light in TOI-7580.03_transit.svg is drawn with
- [TOI-7580.02_folded-light.csv](TOI-7580.02_folded-light.csv), [TOI-7580.02_transits.csv](TOI-7580.02_transits.csv): folded light curve and individual transits
- [TOI-7580.03_folded-light.csv](TOI-7580.03_folded-light.csv), [TOI-7580.03_transits.csv](TOI-7580.03_transits.csv): folded light curve and individual transits
- [TOI-7580_TIC-143168991_light-curve-files.csv](TOI-7580_TIC-143168991_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
