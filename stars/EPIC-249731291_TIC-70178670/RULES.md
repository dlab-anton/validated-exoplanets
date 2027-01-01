# Rules and full measurements: EPIC 249731291

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 249731291.01 | EPIC 249731291.02 |
|---|---|---|
| Period (days) | 10.20494 ± 0.00070 | 23.3259 ± 0.0042 |
| Middle of a transit (BJD, TDB) | 2457993.9220 ± 0.0035 | 2458012.7832 ± 0.0056 |
| Length of the transit (hours) | 7.95 ± 0.11 | 10.48 ± 0.19 |
| Depth (parts per million) | 756 ± 27 | 633 ± 47 |
| Radius (Earth radii) | 6.34 +0.25 −0.21 | 5.81 ± 0.29 |
| Size of the orbit (AU) | 0.1038 ± 0.0022 | 0.1800 ± 0.0037 |
| Equilibrium temperature, no reflection (K) | 1394 ± 24 | 1058 ± 18 |
| Transits measured | 8 | 3 |
| Public TRICERATOPS alone (FPP) | FPP 0.058 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 0.058 %, NFPP below 0.0001 % | FPP 0.031 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 0.031 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.0037 % | 0.057 % |
| With all additions (FPP) | 0.053 % | 0.028 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 249731291: 2.23 ± 0.11 solar radii, 1.445 ± 0.096 solar masses, 6232 ± 134 K, 1049 ± 13 parsecs away, TESS magnitude 12.49, right ascension 227.50971, declination -18.81259 degrees (epoch 2000).

Names of this star: EPIC 249731291, TIC 70178670, Gaia DR3 and DR4 6257273914366076288, 2MASS J15100232-1848453, WISE J151002.32-184845.3, APASS 8739252, Gaia DR2 6257273914366076288, UCAC4 356-072463. Also written: EPIC-249731291, EPIC249731291, TIC-70178670, TIC70178670.

Names of the planets: EPIC 249731291.01, TIC 70178670.01; EPIC 249731291.02, TIC 70178670.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.053 % | the same |
| with larger errors of the light curve | 0.041 % | the same |
| with a heavier star | 0.16 % | the same |
| with a lighter star | 0.0999 % | the same |
| with circular orbits | below 0.0001 % | the same |
| with half the background stars | 0.0064 % | the same |
| with twice the background stars | 0.0063 % | the same |
| with the colours that TRICERATOPS itself uses | 0.0048 % | the same |
| with heavier star and larger errors together | 0.087 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.028 % | the same |
| with larger errors of the light curve | 0.032 % | the same |
| with a heavier star | 0.081 % | the same |
| with a lighter star | 0.001 % | the same |
| with circular orbits | below 0.0001 % | the same |
| with half the background stars | 0.016 % | the same |
| with twice the background stars | 0.016 % | the same |
| with the colours that TRICERATOPS itself uses | 0.025 % | the same |
| with heavier star and larger errors together | 0.095 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 249731291.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 8 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 28.3 times, with the measured noise; 53.4 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.7 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 1.0 minutes earlier than halfway between the odd ones, 0.2 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 82.9 per cent of searches, from 8 orbits (7 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.33, permutation p 0.02 over 50000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 9 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 9 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.035 to 0.19 g/cm3, and this one has 0.18 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00053 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00011 that the period is another one. The equation alone says 5.6e-56. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 6.34 Earth radii, with its error up to 6.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 72 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

**EPIC 249731291.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 3 transits used | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 13.9 times, with the measured noise; 30.5 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 88.5 per cent of searches, from 4 orbits (3 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.13, permutation p 0.71 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 2 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 2 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.027 to 0.19 g/cm3, and this one has 0.18 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00028 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00046 that the period is another one. The equation alone says 3.3e-24. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.00067 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 5.81 Earth radii, with its error up to 6.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 72 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 249731291.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 249731291.02: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-249731291_TIC-70178670.json](EPIC-249731291_TIC-70178670.json): machine-readable summary
- [EPIC-249731291.01_transit_folded_light.csv](EPIC-249731291.01_transit_folded_light.csv): the numbers that the folded light in EPIC-249731291.01_transit.svg is drawn with
- [EPIC-249731291.02_transit_folded_light.csv](EPIC-249731291.02_transit_folded_light.csv): the numbers that the folded light in EPIC-249731291.02_transit.svg is drawn with
- [EPIC-249731291.01_folded-light.csv](EPIC-249731291.01_folded-light.csv), [EPIC-249731291.01_transits.csv](EPIC-249731291.01_transits.csv): folded light curve and individual transits
- [EPIC-249731291.02_folded-light.csv](EPIC-249731291.02_folded-light.csv), [EPIC-249731291.02_transits.csv](EPIC-249731291.02_transits.csv): folded light curve and individual transits
- [EPIC-249731291_TIC-70178670_light-curve-files.csv](EPIC-249731291_TIC-70178670_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
