# Rules and full measurements: TOI-7691

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7691.01 | TOI-7691.91 |
|---|---|---|
| Period (days) | 2.7045015 ± 0.0000034 | 0.8316878 ± 0.0000027 |
| Middle of a transit (BJD, TDB) | 2458685.4030 ± 0.0020 | 2458683.9638 ± 0.0051 |
| Length of the transit (hours) | 1.135 ± 0.038 | 1.242 +0.055 −0.069 |
| Depth (parts per million) | 1936 ± 125 | 486 ± 57 |
| Radius (Earth radii) | 2.99 ± 0.20 | 1.353 ± 0.094 |
| Size of the orbit (AU) | 0.03194 ± 0.00055 | 0.01450 ± 0.00025 |
| Equilibrium temperature, no reflection (K) | 830 ± 12 | 1232 ± 18 |
| Transits measured | 107 | 416 |
| Public TRICERATOPS alone (FPP) | FPP 5.1 %, NFPP 0.05 %; without 68 pixel-excluded neighbours FPP 5 %, NFPP below 0.0001 % | FPP 4.7 %, NFPP 0.94 %; without 68 pixel-excluded neighbours FPP 3.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.6 % | 1.1 % |
| With all additions (FPP) | 0.8 % | 0.63 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-7691: 0.605 ± 0.025 solar radii, 0.592 ± 0.030 solar masses, 3954 ± 96 K, 124.95 ± 0.18 parsecs away, TESS magnitude 12.56, right ascension 280.15317, declination 51.88179 degrees (epoch 2000).

Names of this star: TOI-7691, KIC 12678015, TIC 47762924, Gaia DR3 and DR4 2145443817709801728, 2MASS J18403675+5152544, WISE J184036.76+515254.3, APASS 55684461, Gaia DR2 2145443817709801728, UCAC4 710-061522. Also written: TOI7691, KIC-12678015, KIC12678015, TIC-47762924, TIC47762924.

Names of the planets: TOI-7691.01, KIC 12678015.01, TIC 47762924.01; TOI-7691.91, KIC 12678015.91, TIC 47762924.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.8 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.63 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7691.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 129 transits of which at least half was watched, 107 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.1 times, with the measured noise; 21.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 12 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 1.4 minutes earlier than halfway between the odd ones, 0.2 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 83.0 per cent of searches, from 156 orbits (113 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.16, permutation p 0.77 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9991, all other stars together 0.00087, from 9 sectors. The likeliest other one is 2145443813412425728, 14.1 arcsec away, with 0.00037; it would need an eclipse of 34.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9991, all other stars together 0.00087, from 9 sectors. The likeliest other one is 2145443813412425728, 14.1 arcsec away, with 0.00037; it would need an eclipse of 34.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 2.5 to 27 g/cm3, and this one has 3.8 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.008 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00021 that the period is another one. The equation alone says 1.3e-64. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0085 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.99 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-09 (10.5281/zenodo.25039406) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-09 (10.5281/zenodo.25039406) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 14 sources before the first publication on 2026-12-09 (10.5281/zenodo.25039406) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 20 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

**TOI-7691.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 448 transits of which at least half was watched, 416 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 9.1 times, with the measured noise; 11.5 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 92.5 per cent of searches, from 477 orbits (432 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.16, permutation p 0.13 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9954, all other stars together 0.0046, from 9 sectors. The likeliest other one is 2145443813412425088, 14.3 arcsec away, with 0.002; it would need an eclipse of 5.58 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9954, all other stars together 0.0046, from 9 sectors. The likeliest other one is 2145443813412425088, 14.3 arcsec away, with 0.002; it would need an eclipse of 5.58 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.19 to 5.7 g/cm3, and this one has 3.8 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0063 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00093 that the period is another one. The equation alone says 3.4e-12. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0064 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.35 Earth radii, with its error up to 1.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-09 (10.5281/zenodo.25039406) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-09 (10.5281/zenodo.25039406) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 14 sources before the first publication on 2026-12-09 (10.5281/zenodo.25039406) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 20 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7691.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7691.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7691_TIC-47762924.json](TOI-7691_TIC-47762924.json): machine-readable summary
- [TOI-7691.01_transit_folded_light.csv](TOI-7691.01_transit_folded_light.csv): the numbers that the folded light in TOI-7691.01_transit.svg is drawn with
- [TOI-7691.91_transit_folded_light.csv](TOI-7691.91_transit_folded_light.csv): the numbers that the folded light in TOI-7691.91_transit.svg is drawn with
- [TOI-7691.01_folded-light.csv](TOI-7691.01_folded-light.csv), [TOI-7691.01_transits.csv](TOI-7691.01_transits.csv): folded light curve and individual transits
- [TOI-7691.91_folded-light.csv](TOI-7691.91_folded-light.csv), [TOI-7691.91_transits.csv](TOI-7691.91_transits.csv): folded light curve and individual transits
- [TOI-7691_TIC-47762924_light-curve-files.csv](TOI-7691_TIC-47762924_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
