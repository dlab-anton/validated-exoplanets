# Rules and full measurements: TOI-4639

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4639.01 | TOI-4639.02 |
|---|---|---|
| Period (days) | 3.990668 ± 0.000013 | 13.07808 ± 0.00010 |
| Middle of a transit (BJD, TDB) | 2458768.6858 ± 0.0039 | 2458776.707 +0.009 −0.011 |
| Length of the transit (hours) | 2.891 +0.074 −0.092 | 4.32 ± 0.13 |
| Depth (parts per million) | 732 ± 46 | 955 ± 77 |
| Radius (Earth radii) | 2.88 ± 0.15 | 3.32 ± 0.19 |
| Size of the orbit (AU) | 0.0513 ± 0.0013 | 0.1131 ± 0.0027 |
| Equilibrium temperature, no reflection (K) | 1331 ± 23 | 896 ± 15 |
| Transits measured | 22 | 5 |
| Public TRICERATOPS alone (FPP) | FPP 1.4 %, NFPP below 0.0001 %; without 13 pixel-excluded neighbours FPP 1.4 %, NFPP below 0.0001 % | FPP 1 %, NFPP below 0.0001 %; without 13 pixel-excluded neighbours FPP 1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.49 % | 0.36 % |
| With all additions (FPP) | 0.23 % | 0.18 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-4639: 1.048 ± 0.048 solar radii, 1.135 ± 0.093 solar masses, 6106 ± 139 K, 205.52 ± 0.55 parsecs away, TESS magnitude 10.67, right ascension 27.31447, declination 21.70359 degrees (epoch 2000).

Names of this star: TOI-4639, TIC 91251292, Gaia DR3 and DR4 98115096198891776, 2MASS J01491546+2142129, WISE J014915.48+214212.7, TYC 1212-00192-1, TYC 1212-192-1, APASS 44908160, Gaia DR2 98115096198891776, UCAC4 559-003662. Also written: TOI4639, TIC-91251292, TIC91251292.

Names of the planets: TOI-4639.01, TIC 91251292.01; TOI-4639.02, TIC 91251292.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.23 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.18 % | the same |
| without any one of the 22 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4639.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits of which at least half was watched, 22 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.6 times, with the measured noise; 21.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 94.6 per cent of searches, from 28 orbits (24 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1e-26, from 5 sectors. The likeliest other one is 98114335989268480, 68.6 arcsec away, with 1e-26; it would need an eclipse of 123 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1e-26, from 5 sectors. The likeliest other one is 98114335989268480, 68.6 arcsec away, with 1e-26; it would need an eclipse of 123 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.059 to 1.8 g/cm3, and this one has 1.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00028 that the period is another one. The equation alone says 1e-57. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0024 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.88 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.94, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25173264) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-13 (10.5281/zenodo.25173264) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 13 sources before the first publication on 2026-12-13 (10.5281/zenodo.25173264) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 6 times in a row. It is left alone for 3 more minutes | a duty of whoever publishes |

**TOI-4639.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits of which at least half was watched, 5 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 12.2 times, with the measured noise; 17.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 40.2 per cent of searches, from 12 orbits (7 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 4 sectors. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 4 sectors. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.034 to 1.7 g/cm3, and this one has 1.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00045 that the period is another one. The equation alone says 1.1e-25. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.002 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.32 Earth radii, with its error up to 3.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.94, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25173264) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-13 (10.5281/zenodo.25173264) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 13 sources before the first publication on 2026-12-13 (10.5281/zenodo.25173264) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 6 times in a row. It is left alone for 3 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4639.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-4639.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4639_TIC-91251292.json](TOI-4639_TIC-91251292.json): machine-readable summary
- [TOI-4639.01_transit_folded_light.csv](TOI-4639.01_transit_folded_light.csv): the numbers that the folded light in TOI-4639.01_transit.svg is drawn with
- [TOI-4639.02_transit_folded_light.csv](TOI-4639.02_transit_folded_light.csv): the numbers that the folded light in TOI-4639.02_transit.svg is drawn with
- [TOI-4639.01_folded-light.csv](TOI-4639.01_folded-light.csv), [TOI-4639.01_transits.csv](TOI-4639.01_transits.csv): folded light curve and individual transits
- [TOI-4639.02_folded-light.csv](TOI-4639.02_folded-light.csv), [TOI-4639.02_transits.csv](TOI-4639.02_transits.csv): folded light curve and individual transits
- [TOI-4639_TIC-91251292_light-curve-files.csv](TOI-4639_TIC-91251292_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
