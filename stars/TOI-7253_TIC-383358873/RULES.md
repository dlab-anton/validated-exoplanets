# Rules and full measurements: TOI-7253

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7253.01 |
|---|---|
| Period (days) | 5.424103 ± 0.000022 |
| Middle of a transit (BJD, TDB) | 2459801.0843 ± 0.0022 |
| Length of the transit (hours) | 2.658 ± 0.085 |
| Depth (parts per million) | 2603 ± 168 |
| Radius (Earth radii) | 5.12 ± 0.34 |
| Size of the orbit (AU) | 0.0601 ± 0.0016 |
| Equilibrium temperature, no reflection (K) | 1069 ± 21 |
| Transits measured | 9 |
| Public TRICERATOPS alone (FPP) | FPP 3.1 %, NFPP 0.47 %; without 144 pixel-excluded neighbours FPP 2.6 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.1 % |
| With all additions (FPP) | 0.62 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7253: 0.971 ± 0.045 solar radii, 0.975 ± 0.082 solar masses, 5515 ± 135 K, 274.30 ± 0.86 parsecs away, TESS magnitude 11.77, right ascension 311.71654, declination 8.87308 degrees (epoch 2000.0).

Names of this star: TOI-7253, TIC 383358873, Gaia DR3 and DR4 1750147431650748288, 2MASS J20465196+0852230, WISE J204651.97+085222.8, APASS 38596375, Gaia DR2 1750147431650748288, SDSS DR9 1237652986109559363, UCAC4 495-135157. Also written: TOI7253, TIC-383358873, TIC383358873.

Names of the planet: TOI-7253.01, TIC 383358873.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 10 % | **candidate** |
| without what others wrote | 0.62 % | the same |
| with larger errors of the light curve | 0.86 % | the same |
| with a heavier star | 0.93 % | the same |
| with a lighter star | 0.62 % | the same |
| with circular orbits | 0.82 % | the same |
| with half the background stars | 0.64 % | the same |
| with twice the background stars | 0.66 % | the same |
| with heavier star and larger errors together | 1.3 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7253.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 17.0 times, with the measured noise; 22.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 3.2 minutes earlier than halfway between the odd ones, 0.7 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 45.6 per cent of searches, from 14 orbits (12 orbits at its phase). Exact interval 0.40499 to 0.50732 after 1200 shifts. At phase 0.5 the dip in the transit-protected TESS SPOC light is 1.8 ± 172.8 ppm (0.01 formal sigma, 0.08 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.26, permutation p 0.9 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 31 neighbours excluded, 0 not, 0 could not be tested | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 1.49 arcsec, 0.2 sigma; a pixel is 19.9 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.42 to 3.5 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0062 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00034 that the period is another one. The equation alone says 1.7e-32. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0069 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 5.12 Earth radii, with its error up to 5.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 196 times in a row. It is left alone for 1 more minutes; spectra: vizier.cfa.harvard.edu: redirect loop | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7253.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7253_TIC-383358873.json](TOI-7253_TIC-383358873.json): machine-readable summary
- [TOI-7253.01_transit_folded_light.csv](TOI-7253.01_transit_folded_light.csv): the numbers that the folded light in TOI-7253.01_transit.svg is drawn with
- [TOI-7253.01_folded-light.csv](TOI-7253.01_folded-light.csv), [TOI-7253.01_transits.csv](TOI-7253.01_transits.csv): folded light curve and individual transits
- [TOI-7253_TIC-383358873_light-curve-files.csv](TOI-7253_TIC-383358873_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
