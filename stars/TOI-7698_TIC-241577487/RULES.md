# Rules and full measurements: TOI-7698

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7698.01 | TOI-7698.02 | TOI-7698.03 |
|---|---|---|---|
| Period (days) | 4.570127 ± 0.000010 | 14.715784 ± 0.000042 | 1.2377212 +0.0000016 −0.0000020 |
| Middle of a transit (BJD, TDB) | 2458385.9520 ± 0.0043 | 2458389.0007 ± 0.0045 | 2458386.4490 +0.0036 −0.0027 |
| Length of the transit (hours) | 2.71 ± 0.10 | 3.90 +0.13 −0.16 | 1.745 ± 0.060 |
| Depth (parts per million) | 370 ± 33 | 564 ± 45 | 203 ± 21 |
| Radius (Earth radii) | 1.74 ± 0.10 | 2.12 ± 0.12 | 1.291 ± 0.079 |
| Size of the orbit (AU) | 0.0534 ± 0.0014 | 0.1172 ± 0.0029 | 0.02238 ± 0.00058 |
| Equilibrium temperature, no reflection (K) | 1105 ± 20 | 746 ± 14 | 1708 ± 32 |
| Transits measured | 18 | 8 | 74 |
| Public TRICERATOPS alone (FPP) | FPP 6.5 %, NFPP 0.0059 %; without 18 pixel-excluded neighbours FPP 6.5 %, NFPP below 0.0001 % | FPP 3.9 %, NFPP below 0.0001 %; without 18 pixel-excluded neighbours FPP 3.9 %, NFPP below 0.0001 % | FPP 6.7 %, NFPP 0.024 %; without 18 pixel-excluded neighbours FPP 6.6 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.6 % | 0.91 % | 1.8 % |
| With all additions (FPP) | 0.78 % | 0.47 % | 0.93 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated | validated |

## The star

TOI-7698: 0.879 ± 0.042 solar radii, 0.995 ± 0.082 solar masses, 5649 ± 132 K, 108.00 ± 0.15 parsecs away, TESS magnitude 9.82, right ascension 25.92814, declination -2.62808 degrees (epoch 2000).

Names of this star: TOI-7698, TIC 241577487, Gaia DR3 and DR4 2505430727869990528, 2MASS J01434275-0237410, WISE J014342.76-023741.4, TYC 4685-01461-1, TYC 4685-1461-1, APASS 733358, Gaia DR2 2505430727869990528, UCAC4 437-002203. Also written: TOI7698, TIC-241577487, TIC241577487.

Names of the planets: TOI-7698.01, TIC 241577487.01; TOI-7698.02, TIC 241577487.02; TOI-7698.03, TIC 241577487.03.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.78 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.47 % | the same |
| without any one of the 23 rules | | the same |

**Signal 03: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.93 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7698.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits of which at least half was watched, 18 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.6 times, with the measured noise; 15.6 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 30.9 per cent of searches, from 21 orbits (18 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 6.9e-15, from 3 sectors. The likeliest other one is 2505436534665774592, 73.0 arcsec away, with 6.9e-15; it would need an eclipse of 6.88 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 6.9e-15, from 3 sectors. The likeliest other one is 2505436534665774592, 73.0 arcsec away, with 6.9e-15; it would need an eclipse of 6.88 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.096 to 2.3 g/cm3, and this one has 2.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0078 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00061 that the period is another one. The equation alone says 3.6e-24. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0081 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.74 Earth radii, with its error up to 1.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 50 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

**TOI-7698.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 8 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.7 times, with the measured noise; 17.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes earlier than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 51.0 per cent of searches, from 8 orbits (6 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.4e-14, from 3 sectors. The likeliest other one is 2505436534665774592, 73.0 arcsec away, with 2.4e-14; it would need an eclipse of 9.87 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.4e-14, from 3 sectors. The likeliest other one is 2505436534665774592, 73.0 arcsec away, with 2.4e-14; it would need an eclipse of 9.87 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.14 to 2.7 g/cm3, and this one has 2.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0047 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00032 that the period is another one. The equation alone says 1.6e-25. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0049 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.12 Earth radii, with its error up to 2.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 50 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

**TOI-7698.03: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 81 transits of which at least half was watched, 74 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.6 times, with the measured noise; 14.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 52.5 per cent of searches, from 85 orbits (67 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 0.00011, from 3 sectors. The likeliest other one is 2505430723575206016, 12.2 arcsec away, with 0.00011; it would need an eclipse of 100 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 0.00011, from 3 sectors. The likeliest other one is 2505430723575206016, 12.2 arcsec away, with 0.00011; it would need an eclipse of 100 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.063 to 2.3 g/cm3, and this one has 2.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0093 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00069 that the period is another one. The equation alone says 3.8e-12. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0095 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0.00029 with the neighbours' light counted right (the larger of the two; 7.7e-08 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.29 Earth radii, with its error up to 1.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 50 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7698.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7698.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7698.03: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7698_TIC-241577487.json](TOI-7698_TIC-241577487.json): machine-readable summary
- [TOI-7698.01_transit_folded_light.csv](TOI-7698.01_transit_folded_light.csv): the numbers that the folded light in TOI-7698.01_transit.svg is drawn with
- [TOI-7698.02_transit_folded_light.csv](TOI-7698.02_transit_folded_light.csv): the numbers that the folded light in TOI-7698.02_transit.svg is drawn with
- [TOI-7698.03_transit_folded_light.csv](TOI-7698.03_transit_folded_light.csv): the numbers that the folded light in TOI-7698.03_transit.svg is drawn with
- [TOI-7698.01_folded-light.csv](TOI-7698.01_folded-light.csv), [TOI-7698.01_transits.csv](TOI-7698.01_transits.csv): folded light curve and individual transits
- [TOI-7698.02_folded-light.csv](TOI-7698.02_folded-light.csv), [TOI-7698.02_transits.csv](TOI-7698.02_transits.csv): folded light curve and individual transits
- [TOI-7698.03_folded-light.csv](TOI-7698.03_folded-light.csv), [TOI-7698.03_transits.csv](TOI-7698.03_transits.csv): folded light curve and individual transits
- [TOI-7698_TIC-241577487_light-curve-files.csv](TOI-7698_TIC-241577487_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
