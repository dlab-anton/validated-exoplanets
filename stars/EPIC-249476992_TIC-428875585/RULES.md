# Rules and full measurements: EPIC 249476992

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 249476992.01 | EPIC 249476992.91 |
|---|---|---|
| Period (days) | 7.94376 ± 0.00056 | 12.32939 ± 0.00053 |
| Middle of a transit (BJD, TDB) | 2457994.7537 ± 0.0036 | 2458001.9427 ± 0.0017 |
| Length of the transit (hours) | 3.24 ± 0.10 | 3.826 ± 0.070 |
| Depth (parts per million) | 399 ± 27 | 1068 ± 35 |
| Radius (Earth radii) | 1.768 ± 0.093 | 2.88 ± 0.12 |
| Size of the orbit (AU) | 0.0767 ± 0.0020 | 0.1028 ± 0.0027 |
| Equilibrium temperature, no reflection (K) | 904 ± 18 | 782 ± 16 |
| Transits measured | 10 | 5 |
| Public TRICERATOPS alone (FPP) | FPP 5.8 %, NFPP below 0.0001 %; without 6 pixel-excluded neighbours FPP 5.8 %, NFPP below 0.0001 % | FPP 1.51 %, NFPP below 0.0001 %; without 6 pixel-excluded neighbours FPP 1.51 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.3 % | 0.53 % |
| With all additions (FPP) | 1.2 % | 0.31 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 249476992: 0.874 ± 0.042 solar radii, 0.970 ± 0.083 solar masses, 5558 ± 141 K, 310.9 ± 1.2 parsecs away, TESS magnitude 12.29, right ascension 230.53346, declination -22.02928 degrees (epoch 2000).

Names of this star: EPIC 249476992, TIC 428875585, Gaia DR3 and DR4 6252309619373858688, 2MASS J15220802-2201453, WISE J152208.01-220145.3, APASS 11387426, Gaia DR2 6252309619373858688, UCAC4 340-074034. Also written: EPIC-249476992, EPIC249476992, TIC-428875585, TIC428875585.

Names of the planets: EPIC 249476992.01, TIC 428875585.01; EPIC 249476992.91, TIC 428875585.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.2 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.31 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 249476992.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 10 transits used | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 15.4 times, with the measured noise; 26.0 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.6 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 27.8 per cent of searches, from 12 orbits (11 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.18, permutation p 0.79 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3e-05, from 9 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 6252309619373856768, 22.6 arcsec away, with 3e-05; it would need an eclipse of 4.47 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3e-05, from 9 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 6252309619373856768, 22.6 arcsec away, with 3e-05; it would need an eclipse of 4.47 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.098 to 2.3 g/cm3, and this one has 2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00044 that the period is another one. The equation alone says 4.7e-36. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.77 Earth radii, with its error up to 1.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 68 times in a row. It is left alone for 15 more minutes | a duty of whoever publishes |

**EPIC 249476992.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 6 transits of which at least half was watched, 5 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 30.5 times, with the measured noise; 54.2 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.2 minutes earlier than halfway between the odd ones, 0.3 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 91.1 per cent of searches, from 7 orbits (7 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.17, permutation p 0.8 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 6.1e-05, from 5 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 6252309619373856768, 22.6 arcsec away, with 6.1e-05; it would need an eclipse of 8.44 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 6.1e-05, from 5 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 6252309619373856768, 22.6 arcsec away, with 6.1e-05; it would need an eclipse of 8.44 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.31 to 2.1 g/cm3, and this one has 2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 6.7e-05 that the period is another one. The equation alone says 2.7e-29. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0036 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.88 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 68 times in a row. It is left alone for 15 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 249476992.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 249476992.91: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-249476992_TIC-428875585.json](EPIC-249476992_TIC-428875585.json): machine-readable summary
- [EPIC-249476992.01_transit_folded_light.csv](EPIC-249476992.01_transit_folded_light.csv): the numbers that the folded light in EPIC-249476992.01_transit.svg is drawn with
- [EPIC-249476992.91_transit_folded_light.csv](EPIC-249476992.91_transit_folded_light.csv): the numbers that the folded light in EPIC-249476992.91_transit.svg is drawn with
- [EPIC-249476992.01_folded-light.csv](EPIC-249476992.01_folded-light.csv), [EPIC-249476992.01_transits.csv](EPIC-249476992.01_transits.csv): folded light curve and individual transits
- [EPIC-249476992.91_folded-light.csv](EPIC-249476992.91_folded-light.csv), [EPIC-249476992.91_transits.csv](EPIC-249476992.91_transits.csv): folded light curve and individual transits
- [EPIC-249476992_TIC-428875585_light-curve-files.csv](EPIC-249476992_TIC-428875585_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
