# Rules and full measurements: EPIC 220616148

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 220616148.01 | EPIC 220616148.02 |
|---|---|---|
| Period (days) | 6.7351 ± 0.0012 | 15.1487 +0.0047 −0.0040 |
| Middle of a transit (BJD, TDB) | 2457398.5021 ± 0.0049 | 2457407.8163 ± 0.0092 |
| Length of the transit (hours) | 3.84 ± 0.17 | 4.85 ± 0.24 |
| Depth (parts per million) | 578 ± 35 | 574 ± 46 |
| Radius (Earth radii) | 2.78 ± 0.15 | 2.75 ± 0.18 |
| Size of the orbit (AU) | 0.0714 ± 0.0018 | 0.1229 ± 0.0029 |
| Equilibrium temperature, no reflection (K) | 1137 ± 28 | 867 ± 21 |
| Transits measured | 9 | 3 |
| Public TRICERATOPS alone (FPP) | FPP 1.3 %, NFPP below 0.0001 % | FPP 1.46 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.8 % | 0.84 % |
| With all additions (FPP) | 0.54 % | 0.59 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 220616148: 1.155 ± 0.054 solar radii, 1.081 ± 0.081 solar masses, 5866 ± 158 K, 699.5 ± 7.1 parsecs away, TESS magnitude 13.23, right ascension 14.25231, declination 9.38606 degrees (epoch 2000).

Names of this star: EPIC 220616148, TIC 401493706, Gaia DR3 and DR4 2581107433150151936, 2MASS J00570055+0923097, WISE J005700.55+092309.6, APASS 38331598, Gaia DR2 2581107433150151936, SDSS DR9 1237678832683450462, UCAC4 497-001252. Also written: EPIC-220616148, EPIC220616148, TIC-401493706, TIC401493706.

Names of the planets: EPIC 220616148.01, TIC 401493706.01; EPIC 220616148.02, TIC 401493706.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.54 % | the same |
| with larger errors of the light curve | 0.52 % | the same |
| with a heavier star | 0.75 % | the same |
| with a lighter star | 0.33 % | the same |
| with circular orbits | 0.33 % | the same |
| with half the background stars | 0.55 % | the same |
| with twice the background stars | 0.57 % | the same |
| with the colours that TRICERATOPS itself uses | 0.53 % | the same |
| with heavier star and twice the background stars together | 0.77 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.59 % | the same |
| with larger errors of the light curve | 0.62 % | the same |
| with a heavier star | 0.85 % | the same |
| with a lighter star | 0.44 % | the same |
| with circular orbits | 0.41 % | the same |
| with half the background stars | 0.61 % | the same |
| with twice the background stars | 0.62 % | the same |
| with the colours that TRICERATOPS itself uses | 0.56 % | the same |
| with heavier star and larger errors together | 0.84 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 220616148.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 11 transits of which at least half was watched, 9 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 17.4 times, with the measured noise; 25.7 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 5.4 minutes earlier than halfway between the odd ones, 0.5 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 63.1 per cent of searches, from 12 orbits (10 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.10, permutation p 0.22 over 2000 shuffles, 31 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 11 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 11 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.012 to 1.2 g/cm3, and this one has 0.99 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0054 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 3.6e-31. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0058 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.78 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 76 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

**EPIC 220616148.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits of which at least half was watched, 3 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 10.4 times, with the measured noise; 14.7 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 68.0 per cent of searches, from 5 orbits (5 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.18, permutation p 0.82 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 3 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 3 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.026 to 1.5 g/cm3, and this one has 0.99 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00055 that the period is another one. The equation alone says 5.9e-13. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0063 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.75 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 76 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 220616148.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 220616148.02: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-220616148_TIC-401493706.json](EPIC-220616148_TIC-401493706.json): machine-readable summary
- [EPIC-220616148.01_transit_folded_light.csv](EPIC-220616148.01_transit_folded_light.csv): the numbers that the folded light in EPIC-220616148.01_transit.svg is drawn with
- [EPIC-220616148.02_transit_folded_light.csv](EPIC-220616148.02_transit_folded_light.csv): the numbers that the folded light in EPIC-220616148.02_transit.svg is drawn with
- [EPIC-220616148.01_folded-light.csv](EPIC-220616148.01_folded-light.csv), [EPIC-220616148.01_transits.csv](EPIC-220616148.01_transits.csv): folded light curve and individual transits
- [EPIC-220616148.02_folded-light.csv](EPIC-220616148.02_folded-light.csv), [EPIC-220616148.02_transits.csv](EPIC-220616148.02_transits.csv): folded light curve and individual transits
- [EPIC-220616148_TIC-401493706_light-curve-files.csv](EPIC-220616148_TIC-401493706_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
