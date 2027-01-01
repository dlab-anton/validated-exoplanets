# Rules and full measurements: EPIC 228872473

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 228872473.01 | EPIC 228872473.91 |
|---|---|---|
| Period (days) | 10.5849 ± 0.0032 | 4.39642 ± 0.00074 |
| Middle of a transit (BJD, TDB) | 2457586.576 ± 0.012 | 2457583.6139 ± 0.0067 |
| Length of the transit (hours) | 3.75 ± 0.19 | 2.67 ± 0.18 |
| Depth (parts per million) | 987 ± 108 | 878 ± 99 |
| Radius (Earth radii) | 2.77 ± 0.20 | 2.56 ± 0.19 |
| Size of the orbit (AU) | 0.0901 ± 0.0024 | 0.0504 ± 0.0013 |
| Equilibrium temperature, no reflection (K) | 783 ± 15 | 1047 ± 20 |
| Transits measured | 5 | 11 |
| Public TRICERATOPS alone (FPP) | FPP 1.7 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 1.7 %, NFPP below 0.0001 % | FPP 2.2 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 2.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.99 % | 1.2 % |
| With all additions (FPP) | 0.84 % | 1 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 228872473: 0.867 ± 0.049 solar radii, 0.891 ± 0.073 solar masses, 5235 ± 124 K, 949 ± 22 parsecs away, TESS magnitude 14.87, right ascension 189.51555, declination -3.74263 degrees (epoch 2000).

Names of this star: EPIC 228872473, TIC 51640851, Gaia DR3 and DR4 3681309244991296512, 2MASS J12380373-0344335, WISE J123803.72-034433.4, APASS 2328180, Gaia DR2 3681309244991296512, SDSS DR9 1237650760247214200, UCAC4 432-055555. Also written: EPIC-228872473, EPIC228872473, TIC-51640851, TIC51640851.

Names of the planets: EPIC 228872473.01, TIC 51640851.01; EPIC 228872473.91, TIC 51640851.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.84 % | the same |
| with larger errors of the light curve | 0.92 % | the same |
| with a heavier star | 1.1 % | the same |
| with a lighter star | 0.45 % | the same |
| with circular orbits | 0.7 % | the same |
| with half the background stars | 0.83 % | the same |
| with twice the background stars | 0.86 % | the same |
| with the colours that TRICERATOPS itself uses | 0.86 % | the same |
| with heavier star and larger errors together | 1.2 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1 % | the same |
| with larger errors of the light curve | 1.1 % | the same |
| with a heavier star | 1.2 % | the same |
| with a lighter star | 0.84 % | the same |
| with circular orbits | 0.91 % | the same |
| with half the background stars | 1 % | the same |
| with twice the background stars | 1.1 % | the same |
| with the colours that TRICERATOPS itself uses | 1.1 % | the same |
| with heavier star and larger errors together | 1.2 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 228872473.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 6 transits of which at least half was watched, 5 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 8.9 times, with the measured noise; 12.3 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 57.4 per cent of searches, from 6 orbits (4 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.04, permutation p 0.51 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 5 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 5 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.052 to 2.1 g/cm3, and this one has 1.9 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0084 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.001 that the period is another one. The equation alone says 1.7e-12. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0087 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.77 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 69 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

**EPIC 228872473.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 13 transits of which at least half was watched, 11 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 9.1 times, with the measured noise; 13.5 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes earlier than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 32.2 per cent of searches, from 14 orbits (13 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.03, permutation p 0.48 over 2000 shuffles, 31 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 11 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 11 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.036 to 3.1 g/cm3, and this one has 1.9 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0014 that the period is another one. The equation alone says 4.2e-23. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.56 Earth radii, with its error up to 2.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 69 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 228872473.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 228872473.91: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-228872473_TIC-51640851.json](EPIC-228872473_TIC-51640851.json): machine-readable summary
- [EPIC-228872473.01_transit_folded_light.csv](EPIC-228872473.01_transit_folded_light.csv): the numbers that the folded light in EPIC-228872473.01_transit.svg is drawn with
- [EPIC-228872473.91_transit_folded_light.csv](EPIC-228872473.91_transit_folded_light.csv): the numbers that the folded light in EPIC-228872473.91_transit.svg is drawn with
- [EPIC-228872473.01_folded-light.csv](EPIC-228872473.01_folded-light.csv), [EPIC-228872473.01_transits.csv](EPIC-228872473.01_transits.csv): folded light curve and individual transits
- [EPIC-228872473.91_folded-light.csv](EPIC-228872473.91_folded-light.csv), [EPIC-228872473.91_transits.csv](EPIC-228872473.91_transits.csv): folded light curve and individual transits
- [EPIC-228872473_TIC-51640851_light-curve-files.csv](EPIC-228872473_TIC-51640851_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
