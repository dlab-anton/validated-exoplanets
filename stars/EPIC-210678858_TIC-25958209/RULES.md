# Rules and full measurements: EPIC 210678858

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 210678858.01 | EPIC 210678858.02 |
|---|---|---|
| Period (days) | 31.356802 +0.000074 −0.000061 | 14.8490 ± 0.0012 |
| Middle of a transit (BJD, TDB) | 2457073.0177 ± 0.0015 | 2457070.2217 ± 0.0027 |
| Length of the transit (hours) | 4.918 ± 0.091 | 3.52 ± 0.11 |
| Depth (parts per million) | 1878 ± 59 | 1016 ± 43 |
| Radius (Earth radii) | 3.41 +0.15 −0.11 | 2.46 +0.17 −0.14 |
| Size of the orbit (AU) | 0.1838 ± 0.0040 | 0.1123 ± 0.0025 |
| Equilibrium temperature, no reflection (K) | 504.4 ± 8.3 | 645 ± 11 |
| Transits measured | 2 | 5 |
| Public TRICERATOPS alone (FPP) | FPP 0.68 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 0.68 %, NFPP below 0.0001 % | FPP 1.7 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 1.7 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.21 % | 0.56 % |
| With all additions (FPP) | 0.11 % | 0.34 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 210678858: 0.794 ± 0.036 solar radii, 0.850 ± 0.059 solar masses, 5034 ± 109 K, 218.68 ± 0.60 parsecs away, TESS magnitude 12.08, right ascension 51.54880, declination 18.06667 degrees (epoch 2000).

Names of this star: EPIC 210678858, TIC 25958209, Gaia DR3 and DR4 55913881421161472, 2MASS J03261169+1803599, WISE J032611.72+180359.8, APASS 42886725, Gaia DR2 55913881421161472, SDSS DR9 1237673284662722695, UCAC4 541-006483. Also written: EPIC-210678858, EPIC210678858, TIC-25958209, TIC25958209.

Names of the planets: EPIC 210678858.01, TIC 25958209.01; EPIC 210678858.02, TIC 25958209.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.075 % | the same |
| without what others wrote | 0.11 % | the same |
| with larger errors of the light curve | 0.092 % | the same |
| with a heavier star | 0.12 % | the same |
| with a lighter star | 0.069 % | the same |
| with circular orbits | 0.063 % | the same |
| with half the background stars | 0.075 % | the same |
| with twice the background stars | 0.077 % | the same |
| with the colours that TRICERATOPS itself uses | 0.11 % | the same |
| with heavier star and larger errors together | 0.15 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.34 % | the same |
| with larger errors of the light curve | 0.32 % | the same |
| with a heavier star | 0.3 % | the same |
| with a lighter star | 0.3 % | the same |
| with circular orbits | 0.3 % | the same |
| with half the background stars | 0.3 % | the same |
| with twice the background stars | 0.3 % | the same |
| with the colours that TRICERATOPS itself uses | 0.35 % | the same |
| with larger errors and twice the background stars together | 0.33 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 210678858.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 3 transits used, 2 by K2, 1 more by TESS, as deep | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 35.9 times, with the measured noise; 58.0 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| no second eclipse | holds | 2 orbits cover enough of the phase, too few to ask whether a dip comes back, so only its strength counts: the strongest dip outside the transits has 3.6 sigma, the limit is 5 (2 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.24, permutation p 0.84 over 2000 shuffles, 27 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 0, from 1 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 0, from 1 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. No other star has the light for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.46 to 2.6 g/cm3, and this one has 2.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0012 that the period is another one. The equation alone says 0.0011. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0016 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 3.41 Earth radii, with its error up to 3.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 71 times in a row. It is left alone for 13 more minutes | a duty of whoever publishes |

**EPIC 210678858.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 25.6 times, with the measured noise; 40.0 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.0 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 0.2 minutes later than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 33.3 per cent of searches, from 5 orbits (5 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.03, permutation p 0.5 over 2000 shuffles, 41 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00017, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 55913881421161600, 17.9 arcsec away, with 0.00017; it would need an eclipse of 43.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00017, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 55913881421161600, 17.9 arcsec away, with 0.00017; it would need an eclipse of 43.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.26 to 3.5 g/cm3, and this one has 2.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0034 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00015 that the period is another one. The equation alone says 2.8e-16. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0037 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.46 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 71 times in a row. It is left alone for 13 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 210678858.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 210678858.02: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-210678858_TIC-25958209.json](EPIC-210678858_TIC-25958209.json): machine-readable summary
- [EPIC-210678858.01_transit_folded_light.csv](EPIC-210678858.01_transit_folded_light.csv): the numbers that the folded light in EPIC-210678858.01_transit.svg is drawn with
- [EPIC-210678858.02_transit_folded_light.csv](EPIC-210678858.02_transit_folded_light.csv): the numbers that the folded light in EPIC-210678858.02_transit.svg is drawn with
- [EPIC-210678858.01_folded-light.csv](EPIC-210678858.01_folded-light.csv), [EPIC-210678858.01_transits.csv](EPIC-210678858.01_transits.csv): folded light curve and individual transits
- [EPIC-210678858.02_folded-light.csv](EPIC-210678858.02_folded-light.csv), [EPIC-210678858.02_transits.csv](EPIC-210678858.02_transits.csv): folded light curve and individual transits
- [EPIC-210678858_TIC-25958209_light-curve-files.csv](EPIC-210678858_TIC-25958209_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
