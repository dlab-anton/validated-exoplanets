# Rules and full measurements: TOI-5229

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5229.01 |
|---|---|
| Period (days) | 5.9184650 ± 0.0000064 |
| Middle of a transit (BJD, TDB) | 2458687.7748 ± 0.0015 |
| Length of the transit (hours) | 3.244 ± 0.042 |
| Depth (parts per million) | 1467 ± 41 |
| Radius (Earth radii) | 3.56 ± 0.12 |
| Size of the orbit (AU) | 0.0615 ± 0.0015 |
| Equilibrium temperature, no reflection (K) | 979 ± 18 |
| Transits measured | 138 |
| Public TRICERATOPS alone (FPP) | FPP 0.73 %, NFPP below 0.0001 %; without 36 pixel-excluded neighbours FPP 0.73 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.27 % |
| With all additions (FPP) | 0.22 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5229: 0.910 ± 0.042 solar radii, 0.907 ± 0.079 solar masses, 5278 ± 126 K, 269.52 ± 0.74 parsecs away, TESS magnitude 11.99, right ascension 269.03543, declination 78.21343 degrees (epoch 2000).

Names of this star: TOI-5229, TIC 288428649, Gaia DR3 and DR4 1705361780430398464, 2MASS J17560853+7812484, WISE J175608.52+781247.6, APASS 60722456, Gaia DR2 1705361780430398464, SDSS DR9 1237663229606035550, UCAC4 842-014522. Also written: TOI5229, TIC-288428649, TIC288428649.

Names of the planet: TOI-5229.01, TIC 288428649.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.22 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5229.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 148 transits of which at least half was watched, 138 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 41.0 times, with the measured noise; 54.6 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 39 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes later than halfway between the odd ones, 1.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 92.5 per cent of searches, from 169 orbits (136 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.04, permutation p 0.33 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 4.7e-108, from 39 sectors. The likeliest other one is 1705362055308304384, 67.7 arcsec away, with 4.7e-108; it would need an eclipse of 48.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 4.7e-108, from 39 sectors. The likeliest other one is 1705362055308304384, 67.7 arcsec away, with 4.7e-108; it would need an eclipse of 48.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.37 to 1.7 g/cm3, and this one has 1.7. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0032 that the period is another one. The equation alone says 0.0031. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0026 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.56 Earth radii, with its error up to 3.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-18 (10.5281/zenodo.25388810) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.827142 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 16 sources before the first publication on 2026-12-18 (10.5281/zenodo.25388810) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5229.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5229_TIC-288428649.json](TOI-5229_TIC-288428649.json): machine-readable summary
- [TOI-5229.01_transit_folded_light.csv](TOI-5229.01_transit_folded_light.csv): the numbers that the folded light in TOI-5229.01_transit.svg is drawn with
- [TOI-5229.01_folded-light.csv](TOI-5229.01_folded-light.csv), [TOI-5229.01_transits.csv](TOI-5229.01_transits.csv): folded light curve and individual transits
- [TOI-5229_TIC-288428649_light-curve-files.csv](TOI-5229_TIC-288428649_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
