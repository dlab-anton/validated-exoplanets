# Rules and full measurements: KOI-4551

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-4551.01 | KOI-4551.91 |
|---|---|---|
| Period (days) | 14.71856 +0.00029 −0.00049 | 3.039374 ± 0.000045 |
| Middle of a transit (BJD, TDB) | 2454968.630 +0.017 −0.014 | 2454965.391 +0.013 −0.016 |
| Length of the transit (hours) | 6.40 ± 0.51 | 3.68 +0.40 −0.56 |
| Depth (parts per million) | 128 ± 15 | 53.4 ± 8.2 |
| Radius (Earth radii) | 2.04 ± 0.20 | 1.33 +0.17 −0.14 |
| Size of the orbit (AU) | 0.1255 ± 0.0028 | 0.04377 ± 0.00094 |
| Equilibrium temperature, no reflection (K) | 1037 ± 23 | 1756 ± 39 |
| Transits measured | 71 | 384 |
| Public TRICERATOPS alone (FPP) | FPP 0.7 %, NFPP 0.0042 %; without 16 pixel-excluded neighbours FPP 0.7 %, NFPP below 0.0001 % | FPP 1.1 %, NFPP 0.0099 %; without 15 pixel-excluded neighbours FPP 1.1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.44 % | 0.74 % |
| With all additions (FPP) | 0.45 % | 0.66 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

KOI-4551: 1.789 ± 0.096 solar radii, 1.206 ± 0.087 solar masses, 5698 ± 147 K, 1644 ± 37 parsecs away, TESS magnitude 14.17, right ascension 295.09199, declination 49.94009 degrees (epoch 2000.0).

Names of this star: KOI-4551, KIC 11769689, TIC 27396862, Gaia DR3 and DR4 2135137335013008000, 2MASS J19402207+4956242, WISE J194022.07+495624.2, AP J19402207+4956242, APASS 54457200, Gaia DR2 2135137335013008000, UCAC4 700-069657. Also written: KOI4551, KIC-11769689, KIC11769689, TIC-27396862, TIC27396862.

Names of the planets: KOI-4551.01, KIC 11769689.01, TIC 27396862.01; KOI-4551.91, KIC 11769689.91, TIC 27396862.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.45 % | the same |
| without any one of the 25 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.66 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-4551.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 82 transits of which at least half was watched, 71 of them well enough to be measured alone | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 9.2 times, with the measured noise; 12.3 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.6 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 37.7 per cent of searches, from 96 orbits (75 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.00, permutation p 0.44 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9974, all other stars together 0.0026, from the place that the Kepler project measured (DR25). The likeliest other one is 2135137442390482944, 33.5 arcsec away, with 0.00097; it would need an eclipse of 95.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9974, all other stars together 0.0026, from the place that the Kepler project measured (DR25). The likeliest other one is 2135137442390482944, 33.5 arcsec away, with 0.00097; it would need an eclipse of 95.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.0073 to 0.86 g/cm3, and this one has 0.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0045 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00066 that the period is another one. The equation alone says 8e-16. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | chance of Kepler instrumental noise is below 1e-6 (limit 0.01; 95th percentile below 1e-6 with Burke et al. 2019 section 5 MES scatter 0.8 and reflection at MES 7.5), from Kepler DR25 (92 transits, MES 10.77, score 0.99) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0048 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 2.04 Earth radii, with its error up to 2.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.98251 (limit 0.5); Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.002 (limit 0.015) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 37 times in a row. It is left alone for 7 more minutes | a duty of whoever publishes |

**KOI-4551.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 420 transits of which at least half was watched, 384 of them well enough to be measured alone | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 7.1 times, with the measured noise; 9.1 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | Rowe et al. 2014, section 5.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 62.3 per cent of searches, from 450 orbits (377 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.10, permutation p 0.67 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 46 neighbours excluded, 0 not, 18 could not be tested; the odds count those that are left, and give them 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 1.02 arcsec, 1.2 sigma; a pixel is 4.0 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.01 to 1.7 g/cm3, and this one has 0.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0066 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0011 that the period is another one. The equation alone says 4.3e-09. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | the period is 3.04 days (at most 12 days), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0067 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 1.33 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 37 times in a row. It is left alone for 7 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-4551.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Period of KOI-4551.91: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-4551_TIC-27396862.json](KOI-4551_TIC-27396862.json): machine-readable summary
- [KOI-4551.01_transit_folded_light.csv](KOI-4551.01_transit_folded_light.csv): the numbers that the folded light in KOI-4551.01_transit.svg is drawn with
- [KOI-4551.91_transit_folded_light.csv](KOI-4551.91_transit_folded_light.csv): the numbers that the folded light in KOI-4551.91_transit.svg is drawn with
- [KOI-4551.01_folded-light.csv](KOI-4551.01_folded-light.csv), [KOI-4551.01_transits.csv](KOI-4551.01_transits.csv): folded light curve and individual transits
- [KOI-4551.91_folded-light.csv](KOI-4551.91_folded-light.csv), [KOI-4551.91_transits.csv](KOI-4551.91_transits.csv): folded light curve and individual transits
- [KOI-4551_TIC-27396862_light-curve-files.csv](KOI-4551_TIC-27396862_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
