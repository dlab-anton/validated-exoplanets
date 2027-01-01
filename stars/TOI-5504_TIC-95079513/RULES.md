# Rules and full measurements: TOI-5504

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5504.01 | TOI-5504.91 |
|---|---|---|
| Period (days) | 13.243545 ± 0.000032 | 32.43812 ± 0.00027 |
| Middle of a transit (BJD, TDB) | 2459510.0737 ± 0.0019 | 2459503.9785 +0.0072 −0.0094 |
| Length of the transit (hours) | 4.428 ± 0.083 | 5.92 +0.28 −0.36 |
| Depth (parts per million) | 1726 ± 69 | 842 ± 84 |
| Radius (Earth radii) | 4.89 ± 0.30 | 3.44 ± 0.26 |
| Size of the orbit (AU) | 0.1160 ± 0.0027 | 0.2109 ± 0.0047 |
| Equilibrium temperature, no reflection (K) | 928 ± 15 | 689 ± 11 |
| Transits measured | 10 | 5 |
| Public TRICERATOPS alone (FPP) | FPP 1.9 %, NFPP below 0.0001 %; without 53 pixel-excluded neighbours FPP 1.9 %, NFPP below 0.0001 % | FPP 1 %, NFPP 0.0029 %; without 53 pixel-excluded neighbours FPP 1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.72 % | 0.38 % |
| With all additions (FPP) | 0.49 % | 0.18 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-5504: 1.164 ± 0.055 solar radii, 1.180 ± 0.080 solar masses, 6075 ± 129 K, 254.17 ± 0.88 parsecs away, TESS magnitude 10.83, right ascension 114.62132, declination 26.90962 degrees (epoch 2000).

Names of this star: TOI-5504, TIC 95079513, Gaia DR3 and DR4 872158672130162176, 2MASS J07382911+2654346, WISE J073829.11+265434.3, TYC 1919-01995-1, TYC 1919-1995-1, APASS 47573453, Gaia DR2 872158672130162176, SDSS DR9 1237657594070630488, UCAC4 585-039797. Also written: TOI5504, TIC-95079513, TIC95079513.

Names of the planets: TOI-5504.01, TIC 95079513.01; TOI-5504.91, TIC 95079513.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.49 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.18 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5504.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 10 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 27.0 times, with the measured noise; 38.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | does not hold | 1 of 6 parts have none: TESS S1751 (719 +- 191 ppm, and 1725 should be there) | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.5 minutes earlier than halfway between the odd ones, 0.6 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 11.4 per cent of searches, from 10 orbits (6 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.17, permutation p 0.8 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.5e-05, from 5 sectors. The likeliest other one is 872158706489898752, 47.4 arcsec away, with 1.5e-05; it would need an eclipse of 33.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.5e-05, from 5 sectors. The likeliest other one is 872158706489898752, 47.4 arcsec away, with 1.5e-05; it would need an eclipse of 33.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.2 to 1.6 g/cm3, and this one has 1.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0049 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0002 that the period is another one. The equation alone says 0.00011. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0058 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.89 Earth radii, with its error up to 5.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 60 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

**TOI-5504.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 6 transits of which at least half was watched, 5 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.5 times, with the measured noise; 15.4 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 41.4 per cent of searches, from 5 orbits (2 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.22, permutation p 0.07 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.4e-05, from 4 sectors. The likeliest other one is 872158706489898752, 47.4 arcsec away, with 9.1e-06; it would need an eclipse of 16.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.4e-05, from 4 sectors. The likeliest other one is 872158706489898752, 47.4 arcsec away, with 9.1e-06; it would need an eclipse of 16.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.12 to 1.9 g/cm3, and this one has 1.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0011 that the period is another one. The equation alone says 1.8e-06. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.002 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.44 Earth radii, with its error up to 3.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 60 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5504.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-5504.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5504_TIC-95079513.json](TOI-5504_TIC-95079513.json): machine-readable summary
- [TOI-5504.01_transit_folded_light.csv](TOI-5504.01_transit_folded_light.csv): the numbers that the folded light in TOI-5504.01_transit.svg is drawn with
- [TOI-5504.91_transit_folded_light.csv](TOI-5504.91_transit_folded_light.csv): the numbers that the folded light in TOI-5504.91_transit.svg is drawn with
- [TOI-5504.01_folded-light.csv](TOI-5504.01_folded-light.csv), [TOI-5504.01_transits.csv](TOI-5504.01_transits.csv): folded light curve and individual transits
- [TOI-5504.91_folded-light.csv](TOI-5504.91_folded-light.csv), [TOI-5504.91_transits.csv](TOI-5504.91_transits.csv): folded light curve and individual transits
- [TOI-5504_TIC-95079513_light-curve-files.csv](TOI-5504_TIC-95079513_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
