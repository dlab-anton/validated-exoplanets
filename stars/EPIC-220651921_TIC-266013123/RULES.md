# Rules and full measurements: EPIC 220651921

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 220651921.91 | EPIC 220651921.93 |
|---|---|---|
| Period (days) | 7.0269 ± 0.0015 | 15.8906 ± 0.0041 |
| Middle of a transit (BJD, TDB) | 2457397.150 +0.011 −0.009 | 2457398.9588 +0.0084 −0.0071 |
| Length of the transit (hours) | 1.95 +0.13 −0.18 | 2.64 +0.16 −0.21 |
| Depth (parts per million) | 2167 ± 300 | 1807 ± 286 |
| Radius (Earth radii) | 2.07 ± 0.20 | 1.90 ± 0.17 |
| Size of the orbit (AU) | 0.05470 ± 0.00093 | 0.0942 ± 0.0017 |
| Equilibrium temperature, no reflection (K) | 490.0 ± 8.8 | 373.4 ± 6.7 |
| Transits measured | 7 | 5 |
| Public TRICERATOPS alone (FPP) | FPP 6.2 %, NFPP below 0.0001 % | FPP 4.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2 % | 1.9 % |
| With all additions (FPP) | 1.1 % | 1.1 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 220651921: 0.446 ± 0.020 solar radii, 0.443 ± 0.023 solar masses, 3559 ± 94 K, 206.6 ± 1.3 parsecs away, TESS magnitude 14.78, right ascension 12.77151, declination 10.22611 degrees (epoch 2000.0).

Names of this star: EPIC 220651921, TIC 266013123, Gaia DR3 and DR4 2582169664461920000, 2MASS J00510516+1013341, WISE J005105.13+101333.9, APASS 41013712, Gaia DR2 2582169664461920000, UCAC4 502-001286. Also written: EPIC-220651921, EPIC220651921, TIC-266013123, TIC266013123.

Names of the planets: EPIC 220651921.91, TIC 266013123.91; EPIC 220651921.93, TIC 266013123.93.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.1 % | the same |
| without any one of the 24 rules | | the same |

**Signal 93: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.1 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 220651921.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 8 transits of which at least half was watched, 7 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 8.3 times, with the measured noise; 12.5 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes later than halfway between the odd ones, 0.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 8.6 per cent of searches, from 12 orbits (9 orbits at its phase). Exact interval 0.059135 to 0.11697 after 1200 shifts | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.01, permutation p 0.42 over 2000 shuffles, 27 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 8 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 8 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.25 to 19 g/cm3, and this one has 7 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0013 that the period is another one. The equation alone says 8.2e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.07 Earth radii, with its error up to 2.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 1 January 2027. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 161 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

**EPIC 220651921.93: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 7.0 times, with the measured noise; 9.8 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 1.7 per cent of searches, from 5 orbits (2 orbits at its phase). Exact interval 0.0060675 to 0.032854 after 1200 shifts | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.07, permutation p 0.57 over 2000 shuffles, 29 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 0 neighbours excluded, 0 not, 0 could not be tested | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | not measured. That is told and does not decide: the odds count every neighbour | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.15 to 15 g/cm3, and this one has 7 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0025 that the period is another one. The equation alone says 0.0003. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.90 Earth radii, with its error up to 2.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 1 January 2027. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 161 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 220651921.91: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 220651921.93: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-220651921_TIC-266013123.json](EPIC-220651921_TIC-266013123.json): machine-readable summary
- [EPIC-220651921.91_transit_folded_light.csv](EPIC-220651921.91_transit_folded_light.csv): the numbers that the folded light in EPIC-220651921.91_transit.svg is drawn with
- [EPIC-220651921.93_transit_folded_light.csv](EPIC-220651921.93_transit_folded_light.csv): the numbers that the folded light in EPIC-220651921.93_transit.svg is drawn with
- [EPIC-220651921.91_folded-light.csv](EPIC-220651921.91_folded-light.csv), [EPIC-220651921.91_transits.csv](EPIC-220651921.91_transits.csv): folded light curve and individual transits
- [EPIC-220651921.93_folded-light.csv](EPIC-220651921.93_folded-light.csv), [EPIC-220651921.93_transits.csv](EPIC-220651921.93_transits.csv): folded light curve and individual transits
- [EPIC-220651921_TIC-266013123_light-curve-files.csv](EPIC-220651921_TIC-266013123_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
