# Rules and full measurements: EPIC 211533633

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 211533633.01 |
|---|---|
| Period (days) | 2.1267762 +0.0000035 −0.0000041 |
| Middle of a transit (BJD, TDB) | 2458097.79294 ± 0.00091 |
| Length of the transit (hours) | 1.639 ± 0.052 |
| Depth (parts per million) | 801 ± 35 |
| Radius (Earth radii) | 1.641 +0.082 −0.069 |
| Size of the orbit (AU) | 0.02697 ± 0.00046 |
| Equilibrium temperature, no reflection (K) | 888 ± 14 |
| Transits measured | 27 |
| Public TRICERATOPS alone (FPP) | FPP 4 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.45 % |
| With all additions (FPP) | 0.51 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

EPIC 211533633: 0.589 ± 0.025 solar radii, 0.579 ± 0.030 solar masses, 3940 ± 96 K, 107.96 ± 0.16 parsecs away, TESS magnitude 12.30, right ascension 137.47179, declination 13.61292 degrees (epoch 2000).

Names of this star: EPIC 211533633, TIC 321287452, Gaia DR3 and DR4 606227182062699008, 2MASS J09095323+1336465, WISE J090953.20+133646.4, APASS 41738766, Gaia DR2 606227182062699008, SDSS DR9 1237668289076002850, UCAC4 519-048845. Also written: EPIC-211533633, EPIC211533633, TIC-321287452, TIC321287452.

Names of the planet: EPIC 211533633.01, TIC 321287452.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.52 % | the same |
| without what others wrote | 0.51 % | the same |
| with larger errors of the light curve | 0.54 % | the same |
| with a heavier star | 0.66 % | the same |
| with a lighter star | 0.39 % | the same |
| with circular orbits | 0.34 % | the same |
| with half the background stars | 0.51 % | the same |
| with twice the background stars | 0.53 % | the same |
| with the colours that TRICERATOPS itself uses | 0.48 % | the same |
| with heavier star and larger errors together | 0.67 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 211533633.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 77 transits of which at least half was watched, 27 of them well enough to be measured alone, 35 by K2, 42 more by TESS, as deep | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 22.7 times, with the measured noise; 40.6 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.1 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 11.0 per cent of searches, from 34 orbits (14 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 17 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 17 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.3 to 5 g/cm3, and this one has 4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0051 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00012 that the period is another one. The equation alone says 1.3e-63. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0053 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.64 Earth radii, with its error up to 1.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 76 times in a row. It is left alone for 10 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 211533633.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-211533633_TIC-321287452.json](EPIC-211533633_TIC-321287452.json): machine-readable summary
- [EPIC-211533633.01_transit_folded_light.csv](EPIC-211533633.01_transit_folded_light.csv): the numbers that the folded light in EPIC-211533633.01_transit.svg is drawn with
- [EPIC-211533633.01_folded-light.csv](EPIC-211533633.01_folded-light.csv), [EPIC-211533633.01_transits.csv](EPIC-211533633.01_transits.csv): folded light curve and individual transits
- [EPIC-211533633_TIC-321287452_light-curve-files.csv](EPIC-211533633_TIC-321287452_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
