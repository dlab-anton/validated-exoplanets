# Rules and full measurements: KOI-4811

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-4811.01 |
|---|---|
| Period (days) | 21.74198 +0.00037 −0.00044 |
| Middle of a transit (BJD, TDB) | 2455003.718 ± 0.015 |
| Length of the transit (hours) | 9.26 ± 0.46 |
| Depth (parts per million) | 147 ± 15 |
| Radius (Earth radii) | 2.48 ± 0.19 |
| Size of the orbit (AU) | 0.1637 ± 0.0036 |
| Equilibrium temperature, no reflection (K) | 958 ± 17 |
| Transits measured | 36 |
| Public TRICERATOPS alone (FPP) | FPP 0.59 %, NFPP 0.47 %; without 15 pixel-excluded neighbours FPP 0.12 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.069 % |
| With all additions (FPP) | 0.31 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-4811: 2.08 ± 0.10 solar radii, 1.233 ± 0.083 solar masses, 5578 ± 122 K, 1186 ± 20 parsecs away, TESS magnitude 13.29, right ascension 288.85756, declination 45.09771 degrees (epoch 2000.0).

Names of this star: KOI-4811, KIC 8811490, TIC 158843421, Gaia DR3 and DR4 2127167116961134976, 2MASS J19152581+4505516, WISE J191525.82+450551.7, APASS 53694308, Gaia DR2 2127167116961134976, SPOCS 3869, UCAC4 676-069126. Also written: KOI4811, KIC-8811490, KIC8811490, TIC-158843421, TIC158843421.

Names of the planet: KOI-4811.01, KIC 8811490.01, TIC 158843421.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.31 % | the same |
| without any one of the 25 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-4811.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 36 transits used | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 10.9 times, with the measured noise; 22.4 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 12.0 minutes later than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 42.3 per cent of searches, from 31 orbits (28 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.03, permutation p 0.33 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 6e-05, from the place that the Kepler project measured (DR25). The likeliest other one is 2127167043943022208, 15.7 arcsec away, with 3.7e-05; it would need an eclipse of 87.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 6e-05, from the place that the Kepler project measured (DR25). The likeliest other one is 2127167043943022208, 15.7 arcsec away, with 3.7e-05; it would need an eclipse of 87.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.0027 to 0.32 g/cm3, and this one has 0.19 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00066 that the period is another one. The equation alone says 6.5e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | chance of Kepler instrumental noise is below 1e-6 (limit 0.01; 95th percentile 0.0912 with Burke et al. 2019 section 5 MES scatter 0.8 and reflection at MES 7.5), from Kepler DR25 (35 transits, MES 8.86, score 1.00) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0039 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 2.48 Earth radii, with its error up to 2.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.34 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.982353 (limit 0.5); Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.001 (limit 0.015) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 31 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 37 times in a row. It is left alone for 7 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-4811.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-4811_TIC-158843421.json](KOI-4811_TIC-158843421.json): machine-readable summary
- [KOI-4811.01_transit_folded_light.csv](KOI-4811.01_transit_folded_light.csv): the numbers that the folded light in KOI-4811.01_transit.svg is drawn with
- [KOI-4811.01_folded-light.csv](KOI-4811.01_folded-light.csv), [KOI-4811.01_transits.csv](KOI-4811.01_transits.csv): folded light curve and individual transits
- [KOI-4811_TIC-158843421_light-curve-files.csv](KOI-4811_TIC-158843421_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
