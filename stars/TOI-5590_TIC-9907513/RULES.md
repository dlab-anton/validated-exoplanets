# Rules and full measurements: TOI-5590

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5590.01 |
|---|---|
| Period (days) | 1.2749913 ± 0.0000050 |
| Middle of a transit (BJD, TDB) | 2458843.6224 ± 0.0033 |
| Length of the transit (hours) | 1.31 ± 0.11 |
| Depth (parts per million) | 1005 ± 120 |
| Radius (Earth radii) | 2.30 ± 0.23 |
| Size of the orbit (AU) | 0.01996 ± 0.00048 |
| Equilibrium temperature, no reflection (K) | 1236 ± 24 |
| Transits measured | 47 |
| Public TRICERATOPS alone (FPP) | FPP 6.4 %, NFPP 1.47 %; without 57 pixel-excluded neighbours FPP 5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.6 % |
| With all additions (FPP) | 0.79 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5590: 0.706 ± 0.037 solar radii, 0.649 ± 0.049 solar masses, 4309 ± 107 K, 136.62 ± 0.24 parsecs away, TESS magnitude 11.96, right ascension 110.68980, declination 37.66770 degrees (epoch 2000).

Names of this star: TOI-5590, TIC 9907513, Gaia DR3 and DR4 899665979155524992, 2MASS J07224555+3740037, WISE J072245.52+374003.2, APASS 51162043, Gaia DR2 899665979155524992, SDSS DR9 1237663531325128755, UCAC4 639-039408. Also written: TOI5590, TIC-9907513, TIC9907513.

Names of the planet: TOI-5590.01, TIC 9907513.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.79 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5590.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 48 transits of which at least half was watched, 47 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 9.6 times, with the measured noise; 13.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 3.2 minutes earlier than halfway between the odd ones, 0.8 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 61.9 per cent of searches, from 52 orbits (49 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is -28.6 ± 78.4 ppm (-0.36 formal sigma, -3.61 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.21, permutation p 0.84 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 13 neighbours excluded, 0 not, 0 could not be tested | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 3.67 arcsec, 1.5 sigma; a pixel is 20.7 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.2 to 9 g/cm3, and this one has 2.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0079 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00089 that the period is another one. The equation alone says 5.7e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.008 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.30 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 62 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5590.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5590_TIC-9907513.json](TOI-5590_TIC-9907513.json): machine-readable summary
- [TOI-5590.01_folded-light.csv](TOI-5590.01_folded-light.csv), [TOI-5590.01_transits.csv](TOI-5590.01_transits.csv): folded light curve and individual transits
- [TOI-5590_TIC-9907513_light-curve-files.csv](TOI-5590_TIC-9907513_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/97cce6141658/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-01: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
