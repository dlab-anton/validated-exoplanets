# Rules and full measurements: TOI-4418

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4418.01 | TOI-4418.02 |
|---|---|---|
| Period (days) | 7.6247448 ± 0.0000073 | 25.709342 ± 0.000030 |
| Middle of a transit (BJD, TDB) | 2458664.0147 ± 0.0019 | 2458668.9419 ± 0.0019 |
| Length of the transit (hours) | 2.394 ± 0.059 | 4.227 ± 0.062 |
| Depth (parts per million) | 791 ± 57 | 1493 ± 89 |
| Radius (Earth radii) | 2.35 ± 0.16 | 3.09 ± 0.20 |
| Size of the orbit (AU) | 0.0736 ± 0.0019 | 0.1662 ± 0.0044 |
| Equilibrium temperature, no reflection (K) | 856 ± 19 | 570 ± 13 |
| Transits measured | 23 | 7 |
| Public TRICERATOPS alone (FPP) | FPP 2.6 %, NFPP 0.028 %; without 194 pixel-excluded neighbours FPP 2.6 %, NFPP below 0.0001 % | FPP 0.5 %, NFPP 0.0029 %; without 194 pixel-excluded neighbours FPP 0.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.64 % | 0.102 % |
| With all additions (FPP) | 0.36 % | 0.073 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-4418: 0.806 ± 0.037 solar radii, 0.910 ± 0.080 solar masses, 5360 ± 138 K, 101.04 ± 0.12 parsecs away, TESS magnitude 10.08, right ascension 273.84583, declination -68.59527 degrees (epoch 2000).

Names of this star: TOI-4418, TIC 295593712, Gaia DR3 and DR4 6432780709176553600, 2MASS J18152299-6835429, WISE J181523.08-683542.9, TYC 9290-01159-1, TYC 9290-1159-1, APASS 32224378, Gaia DR2 6432780709176553600, UCAC4 108-118001. Also written: TOI4418, TIC-295593712, TIC295593712.

Names of the planets: TOI-4418.01, TIC 295593712.01; TOI-4418.02, TIC 295593712.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.36 % | the same |
| without any one of the 23 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.073 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4418.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.0 times, with the measured noise; 27.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 96.7 per cent of searches, from 28 orbits (21 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3.1e-05, from 8 sectors. The likeliest other one is 6432780704874982912, 34.9 arcsec away, with 1.1e-05; it would need an eclipse of 4.24 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3.1e-05, from 8 sectors. The likeliest other one is 6432780704874982912, 34.9 arcsec away, with 1.1e-05; it would need an eclipse of 4.24 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.59 to 5.8 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0036 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00023 that the period is another one. The equation alone says 1.5e-38. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0038 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.35 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25127560) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25127560) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 7 sources before the first publication on 2026-12-12 (10.5281/zenodo.25127560) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-4418.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 18.9 times, with the measured noise; 35.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 12.2 per cent of searches, from 14 orbits (5 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.4e-05, from 6 sectors. The likeliest other one is 6432780704874982912, 34.9 arcsec away, with 1.3e-05; it would need an eclipse of 7.56 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.4e-05, from 6 sectors. The likeliest other one is 6432780704874982912, 34.9 arcsec away, with 1.3e-05; it would need an eclipse of 7.56 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.91 to 3.4 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00073 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00019 that the period is another one. The equation alone says 1.8e-15. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0009 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.09 Earth radii, with its error up to 3.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25127560) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25127560) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 7 sources before the first publication on 2026-12-12 (10.5281/zenodo.25127560) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4418.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-4418.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4418_TIC-295593712.json](TOI-4418_TIC-295593712.json): machine-readable summary
- [TOI-4418.01_transit_folded_light.csv](TOI-4418.01_transit_folded_light.csv): the numbers that the folded light in TOI-4418.01_transit.svg is drawn with
- [TOI-4418.02_transit_folded_light.csv](TOI-4418.02_transit_folded_light.csv): the numbers that the folded light in TOI-4418.02_transit.svg is drawn with
- [TOI-4418.01_folded-light.csv](TOI-4418.01_folded-light.csv), [TOI-4418.01_transits.csv](TOI-4418.01_transits.csv): folded light curve and individual transits
- [TOI-4418.02_folded-light.csv](TOI-4418.02_folded-light.csv), [TOI-4418.02_transits.csv](TOI-4418.02_transits.csv): folded light curve and individual transits
- [TOI-4418_TIC-295593712_light-curve-files.csv](TOI-4418_TIC-295593712_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
