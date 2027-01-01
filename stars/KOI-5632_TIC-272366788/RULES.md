# Rules and full measurements: KOI-5632

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-5632.01 |
|---|---|
| Period (days) | 264.46474 ± 0.00092 |
| Middle of a transit (BJD, TDB) | 2454967.9733 ± 0.0030 |
| Length of the transit (hours) | 6.90 ± 0.11 |
| Depth (parts per million) | 478 ± 21 |
| Radius (Earth radii) | 3.24 ± 0.18 |
| Size of the orbit (AU) | 0.875 ± 0.019 |
| Equilibrium temperature, no reflection (K) | 381.8 ± 5.9 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 0.38 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.27 % |
| With all additions (FPP) | 0.26 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-5632: 1.300 ± 0.060 solar radii, 1.269 ± 0.087 solar masses, 6498 ± 138 K, 304.09 ± 0.96 parsecs away, TESS magnitude 10.76, right ascension 296.33814, declination 45.54511 degrees (epoch 2000).

Names of this star: KOI-5632, KIC 9166700, TIC 272366788, Gaia DR3 and DR4 2080175085205622656, 2MASS J19452114+4532424, WISE J194521.15+453242.4, APASS 53731748, Gaia DR2 2080175085205622656, UCAC4 678-075588. Also written: KOI5632, KIC-9166700, KIC9166700, TIC-272366788, TIC272366788.

Names of the planet: KOI-5632.01, KIC 9166700.01, TIC 272366788.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.26 % | the same |
| with larger errors of the light curve | 0.92 % | the same |
| with a heavier star | 0.31 % | the same |
| with a lighter star | 0.2 % | the same |
| with circular orbits | 0.17 % | the same |
| with half the background stars | 0.9 % | the same |
| with twice the background stars | 0.89 % | the same |
| with the colours that TRICERATOPS itself uses | 0.54 % | the same |
| with larger errors and half the background stars together | 0.89 % | the same |
| without any one of the 25 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-5632.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 24.7 times, with the measured noise; 81.2 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.2 minutes earlier than halfway between the odd ones, 0.3 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 79.9 per cent of searches, from 6 orbits (4 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.08, permutation p 0.24 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | saturated pixels with no usable sector or quarter. The odds count every non-arithmetic neighbour without pixel weights, and give them 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 0.02 arcsec, 0.1 sigma; a pixel is 4.0 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.91 to 9.2 g/cm3, and this one has 0.81. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0026 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00018 that the period is another one. The equation alone says 4.2e-19. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | in Kepler DR25 the MES is 29.01 (at least 15, score 0.93), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.006 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 3.24 Earth radii, with its error up to 3.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.03 (limit 0.015); Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.974829 (limit 0.5). same 5 transits; EB/HEB part 0.032; Gaia star radius 1.30 ± 0.06 vs their 1.82 (+0.63/-0.36) solar radii; odd/even 1.8 sigma, no second eclipse (noise 79.9%); public TRICERATOPS 0.00375, with Gaia 0.00268; my FPP 0.26 percent still differs (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 81 times in a row. It is left alone for 4 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-5632.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-5632_TIC-272366788.json](KOI-5632_TIC-272366788.json): machine-readable summary
- [KOI-5632.01_transit_folded_light.csv](KOI-5632.01_transit_folded_light.csv): the numbers that the folded light in KOI-5632.01_transit.svg is drawn with
- [KOI-5632.01_folded-light.csv](KOI-5632.01_folded-light.csv), [KOI-5632.01_transits.csv](KOI-5632.01_transits.csv): folded light curve and individual transits
- [KOI-5632_TIC-272366788_light-curve-files.csv](KOI-5632_TIC-272366788_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
