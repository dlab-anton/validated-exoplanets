# Rules and full measurements: KOI-4520

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-4520.01 |
|---|---|
| Period (days) | 9.33352 ± 0.00030 |
| Middle of a transit (BJD, TDB) | 2454970.621 ± 0.017 |
| Length of the transit (hours) | 6.91 ± 0.49 |
| Depth (parts per million) | 69.2 ± 8.5 |
| Radius (Earth radii) | 1.65 ± 0.13 |
| Size of the orbit (AU) | 0.0919 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 1215 ± 23 |
| Transits measured | 117 |
| Public TRICERATOPS alone (FPP) | FPP 0.19 %, NFPP 0.026 %; without 19 pixel-excluded neighbours FPP 0.17 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.11 % |
| With all additions (FPP) | 0.086 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-4520: 1.986 ± 0.097 solar radii, 1.195 ± 0.084 solar masses, 5423 ± 133 K, 1274 ± 20 parsecs away, TESS magnitude 13.72, right ascension 295.21426, declination 45.32452 degrees (epoch 2000.0).

Names of this star: KOI-4520, KIC 9031703, TIC 271544848, Gaia DR3 and DR4 2079978002044359296, 2MASS J19405142+4519282, WISE J194051.41+451928.1, AP J19405142+4519282, APASS 53727196, Gaia DR2 2079978002044359296, UCAC4 677-071881. Also written: KOI4520, KIC-9031703, KIC9031703, TIC-271544848, TIC271544848.

Names of the planet: KOI-4520.01, KIC 9031703.01, TIC 271544848.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.086 % | the same |
| without any one of the 25 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-4520.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 132 transits of which at least half was watched, 117 of them well enough to be measured alone | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 9.4 times, with the measured noise; 12.5 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 16.0 minutes earlier than halfway between the odd ones, 0.7 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 53.4 per cent of searches, from 153 orbits (124 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.05, permutation p 0.31 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.997, all other stars together 0.003, from the place that the Kepler project measured (DR25). The likeliest other one is 2079978002043954944, 25.6 arcsec away, with 0.0013; it would need an eclipse of 25.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.997, all other stars together 0.003, from the place that the Kepler project measured (DR25). The likeliest other one is 2079978002043954944, 25.6 arcsec away, with 0.0013; it would need an eclipse of 25.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.0026 to 0.35 g/cm3, and this one has 0.22 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00086 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00088 that the period is another one. The equation alone says 4.6e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | in Kepler DR25 the period is 9.33 days (at most 12 days, score 0.95), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.00097 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 1.65 Earth radii, with its error up to 1.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.980101 (limit 0.5); Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.001 (limit 0.015) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 36 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-4520.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-4520_TIC-271544848.json](KOI-4520_TIC-271544848.json): machine-readable summary
- [KOI-4520.01_transit_folded_light.csv](KOI-4520.01_transit_folded_light.csv): the numbers that the folded light in KOI-4520.01_transit.svg is drawn with
- [KOI-4520.01_folded-light.csv](KOI-4520.01_folded-light.csv), [KOI-4520.01_transits.csv](KOI-4520.01_transits.csv): folded light curve and individual transits
- [KOI-4520_TIC-271544848_light-curve-files.csv](KOI-4520_TIC-271544848_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
