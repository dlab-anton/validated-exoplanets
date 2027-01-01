# Rules and full measurements: TIC 231909373

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 231909373.91 | TIC 231909373.92 | TIC 231909373.93 |
|---|---|---|---|
| Period (days) | 4.627080 +0.000012 −0.000020 | 14.447431 ± 0.000052 | 9.578067 +0.000059 −0.000075 |
| Middle of a transit (BJD, TDB) | 2458328.062 +0.012 −0.006 | 2458335.4706 ± 0.0071 | 2458330.282 +0.017 −0.014 |
| Length of the transit (hours) | 3.148 ± 0.092 | 4.20 +0.16 −0.12 | 3.25 ± 0.38 |
| Depth (parts per million) | 540 ± 48 | 844 ± 85 | 462 ± 75 |
| Radius (Earth radii) | 2.45 ± 0.14 | 2.95 ± 0.22 | 2.24 ± 0.23 |
| Size of the orbit (AU) | 0.0542 ± 0.0012 | 0.1169 ± 0.0026 | 0.0888 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 1216 ± 23 | 828 ± 16 | 950 ± 18 |
| Transits measured | 39 | 10 | 18 |
| Public TRICERATOPS alone (FPP) | FPP 2 %, NFPP below 0.0001 %; without 29 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % | FPP 1.1 %, NFPP below 0.0001 %; without 35 pixel-excluded neighbours FPP 1.1 %, NFPP below 0.0001 % | FPP 4.6 %, NFPP below 0.0001 %; without 35 pixel-excluded neighbours FPP 4.6 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.78 % | 0.42 % | 2 % |
| With all additions (FPP) | 0.43 % | 0.22 % | 1 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated | validated |

## The star

TIC 231909373: 1.010 ± 0.047 solar radii, 1.013 ± 0.071 solar masses, 5844 ± 134 K, 296.28 ± 0.92 parsecs away, TESS magnitude 11.56, right ascension 6.55712, declination -64.88301 degrees (epoch 2000.0).

Names of this star: TIC 231909373, Gaia DR3 and DR4 4708315360884311424, 2MASS J00261370-6452588, WISE J002613.75-645258.8, APASS 29731562, Gaia DR2 4708315360884311424, UCAC4 126-000422. Also written: TIC-231909373, TIC231909373.

Names of the planets: TIC 231909373.91; TIC 231909373.92; TIC 231909373.93.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.43 % | the same |
| without any one of the 24 rules | | the same |

**Signal 92: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.22 % | the same |
| without any one of the 24 rules | | the same |

**Signal 93: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 231909373.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 41 transits of which at least half was watched, 39 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.8 times, with the measured noise; 15.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.0 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes earlier than halfway between the odd ones, 0.7 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 57.2 per cent of searches, from 49 orbits (38 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.01, permutation p 0.43 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | the place where the light is lost fits no catalogue star. The odds count every non-arithmetic neighbour without pixel weights, and give them 1.1e-08 (1.1e-08 with the neighbours' light counted right, the larger of the two; 1.8e-11 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 6.72 arcsec, 2.4 sigma; a pixel is 18.9 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.056 to 1.4 g/cm3, and this one has 1.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0043 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00078 that the period is another one. The equation alone says 2.5e-25. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0045 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 1.1e-08 with the neighbours' light counted right (the larger of the two; 1.8e-11 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.45 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TIC 231909373.92: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 12 transits of which at least half was watched, 10 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.6 times, with the measured noise; 14.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 36.8 per cent of searches, from 18 orbits (10 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.05, permutation p 0.31 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 4.1e-12, from 4 sectors. The likeliest other one is 4708315124662045440, 71.5 arcsec away, with 4e-12; it would need an eclipse of 76.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 4.1e-12, from 4 sectors. The likeliest other one is 4708315124662045440, 71.5 arcsec away, with 4e-12; it would need an eclipse of 76.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.066 to 2.1 g/cm3, and this one has 1.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00077 that the period is another one. The equation alone says 5.7e-09. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.95 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TIC 231909373.93: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 21 transits of which at least half was watched, 18 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 7.0 times, with the measured noise; 9.6 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 85.7 per cent of searches, from 26 orbits (19 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.03, permutation p 0.34 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.9e-13, from 5 sectors. The likeliest other one is 4708315124662045440, 71.5 arcsec away, with 1.2e-13; it would need an eclipse of 40.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.9e-13, from 5 sectors. The likeliest other one is 4708315124662045440, 71.5 arcsec away, with 1.2e-13; it would need an eclipse of 40.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.033 to 5.1 g/cm3, and this one has 1.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.003 that the period is another one. The equation alone says 2.8e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.24 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 231909373.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 231909373.92: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 231909373.93: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-231909373.json](TIC-231909373.json): machine-readable summary
- [TIC-231909373.91_transit_folded_light.csv](TIC-231909373.91_transit_folded_light.csv): the numbers that the folded light in TIC-231909373.91_transit.svg is drawn with
- [TIC-231909373.92_transit_folded_light.csv](TIC-231909373.92_transit_folded_light.csv): the numbers that the folded light in TIC-231909373.92_transit.svg is drawn with
- [TIC-231909373.93_transit_folded_light.csv](TIC-231909373.93_transit_folded_light.csv): the numbers that the folded light in TIC-231909373.93_transit.svg is drawn with
- [TIC-231909373.91_folded-light.csv](TIC-231909373.91_folded-light.csv), [TIC-231909373.91_transits.csv](TIC-231909373.91_transits.csv): folded light curve and individual transits
- [TIC-231909373.92_folded-light.csv](TIC-231909373.92_folded-light.csv), [TIC-231909373.92_transits.csv](TIC-231909373.92_transits.csv): folded light curve and individual transits
- [TIC-231909373.93_folded-light.csv](TIC-231909373.93_folded-light.csv), [TIC-231909373.93_transits.csv](TIC-231909373.93_transits.csv): folded light curve and individual transits
- [TIC-231909373_light-curve-files.csv](TIC-231909373_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
