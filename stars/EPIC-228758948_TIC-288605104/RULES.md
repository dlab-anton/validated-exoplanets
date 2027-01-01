# Rules and full measurements: EPIC 228758948

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 228758948.01 |
|---|---|
| Period (days) | 12.201528 +0.000042 −0.000027 |
| Middle of a transit (BJD, TDB) | 2457586.83278 ± 0.00097 |
| Length of the transit (hours) | 4.104 ± 0.070 |
| Depth (parts per million) | 1488 ± 42 |
| Radius (Earth radii) | 3.83 +0.19 −0.13 |
| Size of the orbit (AU) | 0.1063 ± 0.0023 |
| Equilibrium temperature, no reflection (K) | 861 ± 17 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 0.83 %, NFPP 0.00058 %; without 1 pixel-excluded neighbours FPP 0.83 %, NFPP 0.00058 % |
| With Gaia published limits (FPP) | 0.29 % |
| With all additions (FPP) | 0.23 % |
| Part of known neighbours in it (NFPP) | 0.00057 % |
| The rules say | validated |

## The star

EPIC 228758948: 1.001 ± 0.046 solar radii, 1.080 ± 0.077 solar masses, 5822 ± 144 K, 430.3 ± 2.5 parsecs away, TESS magnitude 12.44, right ascension 192.09946, declination -8.52764 degrees (epoch 2000).

Names of this star: EPIC 228758948, TIC 288605104, Gaia DR3 and DR4 3675107415294850816, 2MASS J12482386-0831393, WISE J124823.85-083139.2, APASS 3924888, Gaia DR2 3675107415294850816, SDSS DR9 1237671762635390989, UCAC4 408-057073. Also written: EPIC-228758948, EPIC228758948, TIC-288605104, TIC288605104.

Names of the planet: EPIC 228758948.01, TIC 288605104.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.25 % | the same |
| without what others wrote | 0.23 % | the same |
| with larger errors of the light curve | 0.29 % | the same |
| with a heavier star | 0.35 % | the same |
| with a lighter star | 0.26 % | the same |
| with circular orbits | 0.15 % | the same |
| with half the background stars | 0.17 % | the same |
| with twice the background stars | 0.18 % | the same |
| with the colours that TRICERATOPS itself uses | 0.2 % | the same |
| with heavier star and larger errors together | 0.47 % | **candidate** |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 228758948.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 8 transits used, 5 by K2, 3 more by TESS, as deep | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 39.3 times, with the measured noise; 64.0 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 0.5 minutes later than halfway between the odd ones, 0.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 86.9 per cent of searches, from 4 orbits (4 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.04, permutation p 0.55 over 2000 shuffles, 45 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9983, all other stars together 0.0017, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 3675107415294850944, 8.6 arcsec away, with 0.0017; it would need an eclipse of 2.95 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9983, all other stars together 0.0017, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 3675107415294850944, 8.6 arcsec away, with 0.0017; it would need an eclipse of 2.95 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.32 to 1.7 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 6.1e-05 that the period is another one. The equation alone says 3.4e-12. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0029 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0.00019 with the neighbours' light counted right (the larger of the two; 5.7e-06 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 3.83 Earth radii, with its error up to 4.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.09, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 64 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 228758948.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-228758948_TIC-288605104.json](EPIC-228758948_TIC-288605104.json): machine-readable summary
- [EPIC-228758948.01_transit_folded_light.csv](EPIC-228758948.01_transit_folded_light.csv): the numbers that the folded light in EPIC-228758948.01_transit.svg is drawn with
- [EPIC-228758948.01_folded-light.csv](EPIC-228758948.01_folded-light.csv), [EPIC-228758948.01_transits.csv](EPIC-228758948.01_transits.csv): folded light curve and individual transits
- [EPIC-228758948_TIC-288605104_light-curve-files.csv](EPIC-228758948_TIC-288605104_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
