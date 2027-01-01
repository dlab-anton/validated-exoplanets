# Rules and full measurements: TOI-4322

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4322.01 |
|---|---|
| Period (days) | 13.41903 ± 0.00025 |
| Middle of a transit (BJD, TDB) | 2458417.278 +0.011 −0.014 |
| Length of the transit (hours) | 4.88 +0.34 −0.45 |
| Depth (parts per million) | 375 ± 45 |
| Radius (Earth radii) | 2.36 ± 0.18 |
| Size of the orbit (AU) | 0.1146 ± 0.0031 |
| Equilibrium temperature, no reflection (K) | 928 ± 18 |
| Transits measured | 9 |
| Public TRICERATOPS alone (FPP) | FPP 2.7 %, NFPP 0.081 %; without 20 pixel-excluded neighbours FPP 2.6 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.88 % |
| With all additions (FPP) | 0.45 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4322: 1.181 ± 0.054 solar radii, 1.135 ± 0.089 solar masses, 5994 ± 135 K, 187.96 ± 0.39 parsecs away, TESS magnitude 10.16, right ascension 73.74088, declination -41.34418 degrees (epoch 2000).

Names of this star: TOI-4322, HD 272255, TIC 13883872, Gaia DR3 and DR4 4813630986935633152, 2MASS J04545781-4120390, WISE J045457.84-412039.1, TYC 7590-00298-1, TYC 7590-298-1, APASS 19793891, Gaia DR2 4813630986935633152, UCAC4 244-005369. Also written: TOI4322, HD-272255, HD272255, TIC-13883872, TIC13883872.

Names of the planet: TOI-4322.01, TIC 13883872.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.45 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4322.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 8.9 times, with the measured noise; 12.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 33.9 minutes earlier than halfway between the odd ones, 1.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 46.7 per cent of searches, from 15 orbits (10 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.08, permutation p 0.6 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.4e-05, from 5 sectors. The likeliest other one is 4813630883856419584, 47.3 arcsec away, with 1.4e-05; it would need an eclipse of 4.98 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.4e-05, from 5 sectors. The likeliest other one is 4813630883856419584, 47.3 arcsec away, with 1.4e-05; it would need an eclipse of 4.98 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.018 to 1.6 g/cm3, and this one has 0.97 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0045 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0014 that the period is another one. The equation alone says 1e-10. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0047 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.36 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.0813095 (limit 0.5). classifier score is not an FPP; I also use 1 newer TESS sector (8 to 9 transits, signal-to-noise ratio 8.1 to 8.9), pixel images excluding 4 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4322.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4322_TIC-13883872.json](TOI-4322_TIC-13883872.json): machine-readable summary
- [TOI-4322.01_transit_folded_light.csv](TOI-4322.01_transit_folded_light.csv): the numbers that the folded light in TOI-4322.01_transit.svg is drawn with
- [TOI-4322.01_folded-light.csv](TOI-4322.01_folded-light.csv), [TOI-4322.01_transits.csv](TOI-4322.01_transits.csv): folded light curve and individual transits
- [TOI-4322_TIC-13883872_light-curve-files.csv](TOI-4322_TIC-13883872_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
