# Rules and full measurements: TOI-1404

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1404.01 |
|---|---|
| Period (days) | 6.867406 ± 0.000011 |
| Middle of a transit (BJD, TDB) | 2458686.1118 ± 0.0021 |
| Length of the transit (hours) | 4.05 +0.14 −0.09 |
| Depth (parts per million) | 750 ± 29 |
| Radius (Earth radii) | 3.03 ± 0.22 |
| Size of the orbit (AU) | 0.0741 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 1119 ± 21 |
| Transits measured | 100 |
| Public TRICERATOPS alone (FPP) | FPP 1.3 %, NFPP below 0.0001 %; without 101 pixel-excluded neighbours FPP 1.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.46 % |
| With all additions (FPP) | 0.25 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-1404: 1.045 ± 0.050 solar radii, 1.150 ± 0.096 solar masses, 6172 ± 147 K, 248.02 ± 0.62 parsecs away, TESS magnitude 10.94, right ascension 292.19607, declination 58.61476 degrees (epoch 2000).

Names of this star: TOI-1404, TIC 352239069, Gaia DR3 and DR4 2238641309498813696, 2MASS J19284705+5836531, WISE J192847.05+583653.1, TYC 3933-01073-1, TYC 3933-1073-1, APASS 57839099, Gaia DR2 2238641309498813696, UCAC4 744-057492. Also written: TOI1404, TIC-352239069, TIC352239069.

Names of the planet: TOI-1404.01, TIC 352239069.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.25 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1404.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 108 transits of which at least half was watched, 100 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 29.4 times, with the measured noise; 50.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 26 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 95.1 per cent of searches, from 113 orbits (88 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.01, permutation p 0.43 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9974, all other stars together 0.0026, from 32 sectors. The likeliest other one is 2238641305201248896, 10.1 arcsec away, with 0.0026; it would need an eclipse of 66.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9974, all other stars together 0.0026, from 32 sectors. The likeliest other one is 2238641305201248896, 10.1 arcsec away, with 0.0026; it would need an eclipse of 66.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.09 to 1 g/cm3, and this one has 1.4. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0025 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0001 that the period is another one. The equation alone says 1.8e-152. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0031 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.03 Earth radii, with its error up to 3.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | the star itself varies: the velocities of Gaia vary (p = 0.0001, goodness 4.0, 36 transits; the test of Katz et al. 2023). None of its 36 single speeds makes that alone. Of 56 field stars of Gaia with lines of 16 km/s and a goodness near 4.0, about 29 per cent are pairs. With a companion taken for certain, as the RAVEN pipeline does for a high RUWE, the chance of another cause is 0.027, and both cases together give 0.0095 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25144910) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.895673 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 13 sources before the first publication on 2026-12-12 (10.5281/zenodo.25144910) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 7 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1404.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1404_TIC-352239069.json](TOI-1404_TIC-352239069.json): machine-readable summary
- [TOI-1404.01_transit_folded_light.csv](TOI-1404.01_transit_folded_light.csv): the numbers that the folded light in TOI-1404.01_transit.svg is drawn with
- [TOI-1404.01_folded-light.csv](TOI-1404.01_folded-light.csv), [TOI-1404.01_transits.csv](TOI-1404.01_transits.csv): folded light curve and individual transits
- [TOI-1404_TIC-352239069_light-curve-files.csv](TOI-1404_TIC-352239069_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
