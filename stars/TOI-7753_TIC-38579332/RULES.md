# Rules and full measurements: TOI-7753

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7753.01 | TOI-7753.02 |
|---|---|---|
| Period (days) | 10.678107 ± 0.000053 | 4.863273 +0.000024 −0.000029 |
| Middle of a transit (BJD, TDB) | 2458571.6965 ± 0.0047 | 2458576.138 +0.011 −0.006 |
| Length of the transit (hours) | 3.13 ± 0.13 | 2.07 +0.18 −0.23 |
| Depth (parts per million) | 2227 ± 208 | 1774 ± 188 |
| Radius (Earth radii) | 3.15 ± 0.19 | 2.86 ± 0.28 |
| Size of the orbit (AU) | 0.0817 ± 0.0014 | 0.04844 ± 0.00083 |
| Equilibrium temperature, no reflection (K) | 563.5 ± 8.8 | 732 ± 11 |
| Transits measured | 7 | 17 |
| Public TRICERATOPS alone (FPP) | FPP 2.4 %, NFPP 1.6 %; without 34 pixel-excluded neighbours FPP 0.83 %, NFPP below 0.0001 % | FPP 5.3 %, NFPP 3.4 %; without 34 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.22 % | 0.6 % |
| With all additions (FPP) | 0.11 % | 0.3 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-7753: 0.667 ± 0.029 solar radii, 0.639 ± 0.033 solar masses, 4090 ± 100 K, 125.25 ± 0.20 parsecs away, TESS magnitude 12.09, right ascension 180.32339, declination -18.13086 degrees (epoch 2000).

Names of this star: TOI-7753, TIC 38579332, Gaia DR3 and DR4 3567089709355071744, 2MASS J12011761-1807510, WISE J120117.56-180751.2, APASS 8555193, Gaia DR2 3567089709355071744, UCAC4 360-063818. Also written: TOI7753, TIC-38579332, TIC38579332.

Names of the planets: TOI-7753.01, TIC 38579332.01; TOI-7753.02, TIC 38579332.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 15 % | **candidate** |
| without what others wrote | 0.11 % | the same |
| with larger errors of the light curve | 0.12 % | the same |
| with a heavier star | 0.12 % | the same |
| with a lighter star | 0.11 % | the same |
| with circular orbits | 0.081 % | the same |
| with half the background stars | 0.105 % | the same |
| with twice the background stars | 0.11 % | the same |
| with heavier star and larger errors together | 0.13 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 67 % | **candidate** |
| without what others wrote | 0.3 % | the same |
| with larger errors of the light curve | 0.31 % | the same |
| with a heavier star | 0.31 % | the same |
| with a lighter star | 0.32 % | the same |
| with circular orbits | 0.37 % | the same |
| with half the background stars | 0.3 % | the same |
| with twice the background stars | 0.36 % | the same |
| with circular orbits and twice the background stars together | 0.41 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7753.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.5 times, with the measured noise; 16.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 54.8 per cent of searches, from 10 orbits (8 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9993, all other stars together 0.0007, from 2 sectors. The likeliest other one is 3567089709355072000, 22.0 arcsec away, with 0.00056; it would need an eclipse of 7.18 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9993, all other stars together 0.0007, from 2 sectors. The likeliest other one is 3567089709355072000, 22.0 arcsec away, with 0.00056; it would need an eclipse of 7.18 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.23 to 4 g/cm3, and this one has 3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00049 that the period is another one. The equation alone says 1.4e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.15 Earth radii, with its error up to 3.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

**TOI-7753.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 19 transits of which at least half was watched, 17 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 12.2 times, with the measured noise; 15.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.0 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 16.1 minutes earlier than halfway between the odd ones, 1.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 31.3 per cent of searches, from 20 orbits (19 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 8.9e-05, from 2 sectors. The likeliest other one is 3567089709355072000, 22.0 arcsec away, with 6.8e-05; it would need an eclipse of 5.66 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 8.9e-05, from 2 sectors. The likeliest other one is 3567089709355072000, 22.0 arcsec away, with 6.8e-05; it would need an eclipse of 5.66 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.14 to 10 g/cm3, and this one has 3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.003 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00082 that the period is another one. The equation alone says 6.1e-23. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.86 Earth radii, with its error up to 3.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7753.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7753.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7753_TIC-38579332.json](TOI-7753_TIC-38579332.json): machine-readable summary
- [TOI-7753.01_transit_folded_light.csv](TOI-7753.01_transit_folded_light.csv): the numbers that the folded light in TOI-7753.01_transit.svg is drawn with
- [TOI-7753.02_transit_folded_light.csv](TOI-7753.02_transit_folded_light.csv): the numbers that the folded light in TOI-7753.02_transit.svg is drawn with
- [TOI-7753.01_folded-light.csv](TOI-7753.01_folded-light.csv), [TOI-7753.01_transits.csv](TOI-7753.01_transits.csv): folded light curve and individual transits
- [TOI-7753.02_folded-light.csv](TOI-7753.02_folded-light.csv), [TOI-7753.02_transits.csv](TOI-7753.02_transits.csv): folded light curve and individual transits
- [TOI-7753_TIC-38579332_light-curve-files.csv](TOI-7753_TIC-38579332_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: gave data.json back the pixel files that it had lost; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
