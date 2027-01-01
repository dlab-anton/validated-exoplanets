# Rules and full measurements: TOI-7924

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7924.01 |
|---|---|
| Period (days) | 12.533724 ± 0.000034 |
| Middle of a transit (BJD, TDB) | 2458640.3105 ± 0.0056 |
| Length of the transit (hours) | 4.87 +0.12 −0.10 |
| Depth (parts per million) | 617 ± 30 |
| Radius (Earth radii) | 4.84 ± 0.28 |
| Size of the orbit (AU) | 0.1148 ± 0.0030 |
| Equilibrium temperature, no reflection (K) | 1154 ± 25 |
| Transits measured | 13 |
| Public TRICERATOPS alone (FPP) | FPP 3.1 %, NFPP 0.0095 %; without 634 pixel-excluded neighbours FPP 3.1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.1 % |
| With all additions (FPP) | 0.59 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7924: 1.802 ± 0.084 solar radii, 1.28 ± 0.10 solar masses, 6030 ± 157 K, 223.56 ± 0.57 parsecs away, TESS magnitude 9.72, right ascension 230.96343, declination -70.99159 degrees (epoch 2000.0).

Names of this star: TOI-7924, TIC 263350617, Gaia DR3 and DR4 5795894543028103168, 2MASS J15235122-7059297, WISE J152351.13-705930.2, TYC 9263-01006-1, TYC 9263-1006-1, APASS 34234602, GSC 09263-01006, Gaia DR1 5795894538720809600, Gaia DR2 5795894543028103168, UCAC4 096-065501. Also written: TOI7924, TIC-263350617, TIC263350617.

Names of the planet: TOI-7924.01, TIC 263350617.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.59 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7924.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 15 transits of which at least half was watched, 13 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 22.3 times, with the measured noise; 30.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 15.5 minutes earlier than halfway between the odd ones, 2.0 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 67.4 per cent of searches, from 17 orbits (12 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.05, permutation p 0.32 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 134 neighbours excluded, 2 not, 2 could not be tested; the odds count those that are left, and give them 2.1e-06 (2.1e-06 with the neighbours' light counted right, the larger of the two; 5.9e-09 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | not measured. That is told and does not decide: the odds count every neighbour | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.08 to 1.1 g/cm3, and this one has 0.31 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00015 that the period is another one. The equation alone says 4.8e-47. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0067 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 2.1e-06 with the neighbours' light counted right (the larger of the two; 5.9e-09 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.84 Earth radii, with its error up to 5.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7924.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7924_TIC-263350617.json](TOI-7924_TIC-263350617.json): machine-readable summary
- [TOI-7924.01_transit_folded_light.csv](TOI-7924.01_transit_folded_light.csv): the numbers that the folded light in TOI-7924.01_transit.svg is drawn with
- [TOI-7924.01_folded-light.csv](TOI-7924.01_folded-light.csv), [TOI-7924.01_transits.csv](TOI-7924.01_transits.csv): folded light curve and individual transits
- [TOI-7924_TIC-263350617_light-curve-files.csv](TOI-7924_TIC-263350617_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
