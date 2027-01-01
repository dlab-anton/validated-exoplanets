# Rules and full measurements: EPIC 210696763

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 210696763.01 | EPIC 210696763.02 |
|---|---|---|
| Period (days) | 3.64979 ± 0.00037 | 5.76745 ± 0.00072 |
| Middle of a transit (BJD, TDB) | 2457065.1489 ± 0.0042 | 2457068.2121 ± 0.0047 |
| Length of the transit (hours) | 1.392 ± 0.074 | 1.628 ± 0.078 |
| Depth (parts per million) | 1411 ± 136 | 1876 ± 173 |
| Radius (Earth radii) | 1.265 ± 0.076 | 1.456 ± 0.084 |
| Size of the orbit (AU) | 0.03122 ± 0.00054 | 0.04237 ± 0.00072 |
| Equilibrium temperature, no reflection (K) | 521.2 ± 7.6 | 447.5 ± 6.5 |
| Transits measured | 12 | 8 |
| Public TRICERATOPS alone (FPP) | FPP 4.3 %, NFPP below 0.0001 %; without 2 pixel-excluded neighbours FPP 4.3 %, NFPP below 0.0001 % | FPP 4.3 %, NFPP below 0.0001 %; without 2 pixel-excluded neighbours FPP 4.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.99 % | 0.95 % |
| With all additions (FPP) | 0.78 % | 0.72 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 210696763: 0.327 ± 0.014 solar radii, 0.308 ± 0.016 solar masses, 3342 ± 80 K, 92.88 ± 0.23 parsecs away, TESS magnitude 14.11, right ascension 52.83457, declination 18.31625 degrees (epoch 2000).

Names of this star: EPIC 210696763, TIC 26055820, Gaia DR3 and DR4 56684261115562880, 2MASS J03312030+1818584, WISE J033120.31+181858.0, APASS 42891660, Gaia DR2 56684261115562880, UCAC4 542-006698. Also written: EPIC-210696763, EPIC210696763, TIC-26055820, TIC26055820.

Names of the planets: EPIC 210696763.01, TIC 26055820.01; EPIC 210696763.02, TIC 26055820.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.78 % | the same |
| with larger errors of the light curve | 0.85 % | the same |
| with a heavier star | 1 % | the same |
| with a lighter star | 0.55 % | the same |
| with circular orbits | 0.44 % | the same |
| with half the background stars | 0.77 % | the same |
| with twice the background stars | 0.85 % | the same |
| with the colours that TRICERATOPS itself uses | 0.77 % | the same |
| with heavier star and twice the background stars together | 1.1 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.72 % | the same |
| with larger errors of the light curve | 0.78 % | the same |
| with a heavier star | 0.93 % | the same |
| with a lighter star | 0.53 % | the same |
| with circular orbits | 0.44 % | the same |
| with half the background stars | 0.73 % | the same |
| with twice the background stars | 0.76 % | the same |
| with the colours that TRICERATOPS itself uses | 0.72 % | the same |
| with heavier star and larger errors together | 0.97 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 210696763.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 18 transits of which at least half was watched, 12 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 10.9 times, with the measured noise; 14.4 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 11.7 minutes later than halfway between the odd ones, 1.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 38.7 per cent of searches, from 19 orbits (11 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.33, permutation p 0.97 over 2000 shuffles, 41 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 16 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 16 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.33 to 15 g/cm3, and this one has 12 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0078 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00071 that the period is another one. The equation alone says 9.9e-28. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0081 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.26 Earth radii, with its error up to 1.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 76 times in a row. It is left alone for 8 more minutes | a duty of whoever publishes |

**EPIC 210696763.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 8 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 11.8 times, with the measured noise; 17.3 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 3.9 minutes later than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 31.0 per cent of searches, from 12 orbits (6 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.25, permutation p 0.85 over 2000 shuffles, 25 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 12 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 12 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.4 to 15 g/cm3, and this one has 12 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0072 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00041 that the period is another one. The equation alone says 3.5e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0074 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.46 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 76 times in a row. It is left alone for 8 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 210696763.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 210696763.02: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-210696763_TIC-26055820.json](EPIC-210696763_TIC-26055820.json): machine-readable summary
- [EPIC-210696763.01_transit_folded_light.csv](EPIC-210696763.01_transit_folded_light.csv): the numbers that the folded light in EPIC-210696763.01_transit.svg is drawn with
- [EPIC-210696763.02_transit_folded_light.csv](EPIC-210696763.02_transit_folded_light.csv): the numbers that the folded light in EPIC-210696763.02_transit.svg is drawn with
- [EPIC-210696763.01_folded-light.csv](EPIC-210696763.01_folded-light.csv), [EPIC-210696763.01_transits.csv](EPIC-210696763.01_transits.csv): folded light curve and individual transits
- [EPIC-210696763.02_folded-light.csv](EPIC-210696763.02_folded-light.csv), [EPIC-210696763.02_transits.csv](EPIC-210696763.02_transits.csv): folded light curve and individual transits
- [EPIC-210696763_TIC-26055820_light-curve-files.csv](EPIC-210696763_TIC-26055820_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
