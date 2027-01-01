# Rules and full measurements: TOI-2112

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2112.01 | TOI-2112.03 |
|---|---|---|
| Period (days) | 14.010990 ± 0.000041 | 28.37145 ± 0.00023 |
| Middle of a transit (BJD, TDB) | 2458777.0657 ± 0.0027 | 2458786.9286 ± 0.0071 |
| Length of the transit (hours) | 5.98 ± 0.11 | 7.79 ± 0.28 |
| Depth (parts per million) | 643 ± 38 | 524 ± 42 |
| Radius (Earth radii) | 4.14 ± 0.21 | 3.79 ± 0.20 |
| Size of the orbit (AU) | 0.1309 ± 0.0031 | 0.2085 ± 0.0049 |
| Equilibrium temperature, no reflection (K) | 1207 ± 20 | 956 ± 16 |
| Transits measured | 14 | 8 |
| Public TRICERATOPS alone (FPP) | FPP 1.1 %, NFPP 0.00029 %; without 255 pixel-excluded neighbours FPP 1.1 %, NFPP below 0.0001 % | FPP 1 %, NFPP 0.012 %; without 255 pixel-excluded neighbours FPP 0.99 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.25 % | 0.28 % |
| With all additions (FPP) | 0.18 % | 0.21 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated, withdrawn |

## The star

TOI-2112: 1.589 ± 0.076 solar radii, 1.52 ± 0.12 solar masses, 7178 ± 162 K, 86.035 ± 0.088 parsecs away, TESS magnitude 7.18, right ascension 343.85385, declination 70.29728 degrees (epoch 2000).

Names of this star: TOI-2112, HD 216925, HIP 113195, TIC 427320001, Gaia DR3 and DR4 2225859933504206080, 2MASS J22552493+7017500, WISE J225525.03+701749.9, TYC 4481-01018-1, TYC 4481-1018-1, APASS 60128594, Gaia DR2 2225859933504206080, UCAC4 802-034546. Also written: TOI2112, HD-216925, HD216925, HIP-113195, HIP113195, TIC-427320001, TIC427320001.

Names of the planets: TOI-2112.01, TIC 427320001.01; TOI-2112.03, TIC 427320001.03.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.18 % | the same |
| without any one of the 24 rules | | the same |

**Signal 03: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.21 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2112.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 15 transits of which at least half was watched, 14 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 17.8 times, with the measured noise; 40.6 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes earlier than halfway between the odd ones, 1.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 90.9 per cent of searches, from 22 orbits (17 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show a wave (within-wing lag-1 +0.88, 5.2 sigma, permutation p 2e-05); explained by manual light-curve and pixel check: the 7178 K host star pulsates at 16 to 18 hours; removing the pulsations removes the folded wave (permutation p = 0.32) while all 14 transits remain on the star with the same depth and duration | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.1e-05, from 9 sectors. The likeliest other one is 2225859864784737280, 32.8 arcsec away, with 1.1e-05; it would need an eclipse of 57.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.1e-05, from 9 sectors. The likeliest other one is 2225859864784737280, 32.8 arcsec away, with 1.1e-05; it would need an eclipse of 57.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.054 to 0.63 g/cm3, and this one has 0.53 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 7.6e-93. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0019 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.14 Earth radii, with its error up to 4.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but the auto-fpp catalogue doubts it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.0330945 (limit 0.5). classifier score is not an FPP; I also use 4 newer TESS sectors (10 to 14 transits, signal-to-noise ratio 14.0 to 17.8), pixel images excluding 49 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 58 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

**TOI-2112.03: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 8 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.0 times, with the measured noise; 31.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 16.0 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 91.8 per cent of searches, from 12 orbits (6 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.04, permutation p 0.53 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3e-06, from 8 sectors. The likeliest other one is 2225859864784737280, 32.8 arcsec away, with 3e-06; it would need an eclipse of 47.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3e-06, from 8 sectors. The likeliest other one is 2225859864784737280, 32.8 arcsec away, with 3e-06; it would need an eclipse of 47.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.017 to 0.59 g/cm3, and this one has 0.53 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0021 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00067 that the period is another one. The equation alone says 1.6e-34. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.79 Earth radii, with its error up to 4.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 58 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2112.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-2112.03: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2112_TIC-427320001.json](TOI-2112_TIC-427320001.json): machine-readable summary
- [TOI-2112.01_transit_folded_light.csv](TOI-2112.01_transit_folded_light.csv): the numbers that the folded light in TOI-2112.01_transit.svg is drawn with
- [TOI-2112.03_transit_folded_light.csv](TOI-2112.03_transit_folded_light.csv): the numbers that the folded light in TOI-2112.03_transit.svg is drawn with
- [TOI-2112.01_folded-light.csv](TOI-2112.01_folded-light.csv), [TOI-2112.01_transits.csv](TOI-2112.01_transits.csv): folded light curve and individual transits
- [TOI-2112.03_folded-light.csv](TOI-2112.03_folded-light.csv), [TOI-2112.03_transits.csv](TOI-2112.03_transits.csv): folded light curve and individual transits
- [TOI-2112_TIC-427320001_light-curve-files.csv](TOI-2112_TIC-427320001_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
