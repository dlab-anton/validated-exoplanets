# Rules and full measurements: TOI-1449

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1449.01 | TOI-1449.91 |
|---|---|---|
| Period (days) | 21.388635 ± 0.000047 | 38.74922 ± 0.00042 |
| Middle of a transit (BJD, TDB) | 2458691.6216 +0.0027 −0.0032 | 2458710.196 ± 0.014 |
| Length of the transit (hours) | 3.171 ± 0.089 | 4.54 +0.17 −0.20 |
| Depth (parts per million) | 1713 ± 112 | 1525 ± 151 |
| Radius (Earth radii) | 2.62 ± 0.17 | 2.42 ± 0.15 |
| Size of the orbit (AU) | 0.1275 ± 0.0022 | 0.1891 ± 0.0033 |
| Equilibrium temperature, no reflection (K) | 413.3 ± 6.0 | 339.4 ± 5.0 |
| Transits measured | 8 | 3 |
| Public TRICERATOPS alone (FPP) | FPP 3.3 %, NFPP 1.46 %; without 1537 pixel-excluded neighbours FPP 1.9 %, NFPP below 0.0001 % | FPP 4.9 %, NFPP 3.6 %; without 1535 pixel-excluded neighbours FPP 1.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.32 % | 0.29 % |
| With all additions (FPP) | 0.22 % | 0.27 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-1449: 0.619 ± 0.026 solar radii, 0.603 ± 0.031 solar masses, 3891 ± 94 K, 56.187 ± 0.033 parsecs away, TESS magnitude 10.74, right ascension 300.70785, declination 39.66815 degrees (epoch 2000).

Names of this star: TOI-1449, KIC 4605317, TIC 356158613, Gaia DR3 and DR4 2074007615247380096, 2MASS J20024988+3940053, WISE J200250.01+394005.8, TYC 3154-00921-1, TYC 3154-921-1, Gaia DR2 2074007615247380096, UCAC4 649-083044. Also written: TOI1449, KIC-4605317, KIC4605317, TIC-356158613, TIC356158613.

Names of the planets: TOI-1449.01, KIC 4605317.01, TIC 356158613.01; TOI-1449.91, KIC 4605317.91, TIC 356158613.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.22 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.27 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1449.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 8 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.2 times, with the measured noise; 25.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes earlier than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 46.0 per cent of searches, from 12 orbits (9 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.11, permutation p 0.21 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 279 neighbours excluded, 5 not, 0 could not be tested; the odds count those that are left, and give them 2.6e-10 (2.6e-10 with the neighbours' light counted right, the larger of the two; 1.1e-12 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 8.70 arcsec, 3.0 sigma; a pixel is 19.1 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.77 to 7.5 g/cm3, and this one has 3.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00047 that the period is another one. The equation alone says 1.6e-25. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0024 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 2.6e-10 with the neighbours' light counted right (the larger of the two; 1.1e-12 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.62 Earth radii, with its error up to 2.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 59 times in a row. It is left alone for 15 more minutes | a duty of whoever publishes |

**TOI-1449.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits of which at least half was watched, 3 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 8.9 times, with the measured noise; 14.2 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 23.1 per cent of searches, from 9 orbits (8 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.11, permutation p 0.7 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 278 neighbours excluded, 4 not, 3 could not be tested; the odds count those that are left, and give them 4.7e-05 (4.7e-05 with the neighbours' light counted right, the larger of the two; 2.5e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 6.22 arcsec, 1.0 sigma; a pixel is 19.7 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.12 to 4.7 g/cm3, and this one has 3.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0027 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0005 that the period is another one. The equation alone says 2.8e-06. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.003 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 4.7e-05 with the neighbours' light counted right (the larger of the two; 2.5e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.42 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 59 times in a row. It is left alone for 15 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1449.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Period of TOI-1449.91: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1449_TIC-356158613.json](TOI-1449_TIC-356158613.json): machine-readable summary
- [TOI-1449.01_transit_folded_light.csv](TOI-1449.01_transit_folded_light.csv): the numbers that the folded light in TOI-1449.01_transit.svg is drawn with
- [TOI-1449.91_transit_folded_light.csv](TOI-1449.91_transit_folded_light.csv): the numbers that the folded light in TOI-1449.91_transit.svg is drawn with
- [TOI-1449.01_folded-light.csv](TOI-1449.01_folded-light.csv), [TOI-1449.01_transits.csv](TOI-1449.01_transits.csv): folded light curve and individual transits
- [TOI-1449.91_folded-light.csv](TOI-1449.91_folded-light.csv), [TOI-1449.91_transits.csv](TOI-1449.91_transits.csv): folded light curve and individual transits
- [TOI-1449_TIC-356158613_light-curve-files.csv](TOI-1449_TIC-356158613_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
