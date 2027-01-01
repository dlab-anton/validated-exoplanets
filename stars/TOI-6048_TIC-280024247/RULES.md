# Rules and full measurements: TOI-6048

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6048.01 |
|---|---|
| Period (days) | 5.494767 ± 0.000013 |
| Middle of a transit (BJD, TDB) | 2458794.5334 ± 0.0025 |
| Length of the transit (hours) | 3.448 ± 0.076 |
| Depth (parts per million) | 1033 ± 54 |
| Radius (Earth radii) | 5.68 ± 0.34 |
| Size of the orbit (AU) | 0.0668 ± 0.0017 |
| Equilibrium temperature, no reflection (K) | 1502 ± 31 |
| Transits measured | 12 |
| Public TRICERATOPS alone (FPP) | FPP 4.3 %, NFPP below 0.0001 %; without 243 pixel-excluded neighbours FPP 4.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.7 % |
| With all additions (FPP) | 0.79 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6048: 1.651 ± 0.080 solar radii, 1.31 ± 0.11 solar masses, 6269 ± 179 K, 276.06 ± 0.87 parsecs away, TESS magnitude 10.40, right ascension 53.35730, declination 59.98885 degrees (epoch 2000).

Names of this star: TOI-6048, TIC 280024247, Gaia DR3 and DR4 450323614434887936, Gaia DR3 450323614436230656, 2MASS J03332575+5959198, WISE J033325.78+595919.8, TYC 3728-00319-1, TYC 3728-319-1, APASS 58205403, Gaia DR2 450323614434887936, UCAC4 750-029372. Also written: TOI6048, TIC-280024247, TIC280024247.

Names of the planet: TOI-6048.01, TIC 280024247.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.79 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6048.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 14 transits of which at least half was watched, 12 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 20.3 times, with the measured noise; 26.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.7 minutes earlier than halfway between the odd ones, 0.2 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 93.0 per cent of searches, from 18 orbits (14 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.20, permutation p 0.1 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 45 neighbours excluded, 0 not, 1 could not be tested; the odds count those that are left, and give them 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 1.62 arcsec, 0.2 sigma; a pixel is 19.6 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.21 to 1.5 g/cm3, and this one has 0.41 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0079 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 9.9e-49. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0085 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 5.68 Earth radii, with its error up to 6.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.914967 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 61 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6048.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6048_TIC-280024247.json](TOI-6048_TIC-280024247.json): machine-readable summary
- [TOI-6048.01_transit_folded_light.csv](TOI-6048.01_transit_folded_light.csv): the numbers that the folded light in TOI-6048.01_transit.svg is drawn with
- [TOI-6048.01_folded-light.csv](TOI-6048.01_folded-light.csv), [TOI-6048.01_transits.csv](TOI-6048.01_transits.csv): folded light curve and individual transits
- [TOI-6048_TIC-280024247_light-curve-files.csv](TOI-6048_TIC-280024247_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
