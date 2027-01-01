# Rules and full measurements: TOI-7356

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7356.01 | TOI-7356.91 |
|---|---|---|
| Period (days) | 17.39839 ± 0.00011 | 8.005833 +0.000076 −0.000062 |
| Middle of a transit (BJD, TDB) | 2459852.0042 ± 0.0030 | 2459825.6449 +0.0039 −0.0031 |
| Length of the transit (hours) | 3.74 ± 0.12 | 3.19 ± 0.12 |
| Depth (parts per million) | 2197 ± 154 | 950 ± 103 |
| Radius (Earth radii) | 3.80 ± 0.25 | 2.64 ± 0.17 |
| Size of the orbit (AU) | 0.1304 ± 0.0034 | 0.0763 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 672 ± 13 | 879 ± 17 |
| Transits measured | 3 | 7 |
| Public TRICERATOPS alone (FPP) | FPP 1.53 %, NFPP below 0.0001 %; without 19 pixel-excluded neighbours FPP 1.53 %, NFPP below 0.0001 % | FPP 2.7 %, NFPP below 0.0001 %; without 17 pixel-excluded neighbours FPP 2.7 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.51 % | 0.88 % |
| With all additions (FPP) | 0.25 % | 0.45 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-7356: 0.808 ± 0.038 solar radii, 0.970 ± 0.083 solar masses, 5601 ± 137 K, 166.24 ± 0.35 parsecs away, TESS magnitude 11.01, right ascension 357.40920, declination 11.09190 degrees (epoch 2000).

Names of this star: TOI-7356, TIC 402992891, Gaia DR3 and DR4 2760577967373990784, 2MASS J23493820+1105307, WISE J234938.26+110530.5, TYC 1173-00113-1, TYC 1173-113-1, APASS 41366023, Gaia DR1 2760577963077772800, Gaia DR2 2760577967373990784, SDSS DR9 1237679320161976375, UCAC4 506-147935. Also written: TOI7356, TIC-402992891, TIC402992891.

Names of the planets: TOI-7356.01, TIC 402992891.01; TOI-7356.91, TIC 402992891.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.25 % | the same |
| without any one of the 23 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.45 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7356.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits of which at least half was watched, 3 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.0 times, with the measured noise; 23.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | 3 orbits cover enough of the phase, too few to ask whether a dip comes back, so only its strength counts: the strongest dip outside the transits has 3.4 sigma, the limit is 5 (3 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.01, permutation p 0.46 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.2e-07, from 2 sectors. The likeliest other one is 2760577963077816960, 27.6 arcsec away, with 1.2e-07; it would need an eclipse of 121 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.2e-07, from 2 sectors. The likeliest other one is 2760577963077816960, 27.6 arcsec away, with 1.2e-07; it would need an eclipse of 121 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.4 to 3.7 g/cm3, and this one has 2.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0025 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00035 that the period is another one. The equation alone says 4.7e-09. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0028 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.80 Earth radii, with its error up to 4.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-16 (10.5281/zenodo.25304883) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-16 (10.5281/zenodo.25304883) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-16 (10.5281/zenodo.25304883) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 11 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

**TOI-7356.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 9.8 times, with the measured noise; 14.4 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes earlier than halfway between the odd ones, 1.7 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 98.5 per cent of searches, from 8 orbits (6 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.05, permutation p 0.55 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | the place where the light is lost fits no catalogue star. The odds count every non-arithmetic neighbour without pixel weights, and give them 0.0005 (0.0005 with the neighbours' light counted right, the larger of the two; 8.3e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 14.60 arcsec, 1.0 sigma; a pixel is 19.6 arcsec wide. Single sectors scatter 3.1 times wider than their errors, which is counted | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.062 to 2.3 g/cm3, and this one has 2.6. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0045 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0013 that the period is another one. The equation alone says 5.3e-14. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0047 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0.0005 with the neighbours' light counted right (the larger of the two; 8.3e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.64 Earth radii, with its error up to 2.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-20 (10.5281/zenodo.25490617) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-20 (10.5281/zenodo.25490617) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-20 (10.5281/zenodo.25490617) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 11 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7356.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-7356.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7356_TIC-402992891.json](TOI-7356_TIC-402992891.json): machine-readable summary
- [TOI-7356.01_transit_folded_light.csv](TOI-7356.01_transit_folded_light.csv): the numbers that the folded light in TOI-7356.01_transit.svg is drawn with
- [TOI-7356.91_transit_folded_light.csv](TOI-7356.91_transit_folded_light.csv): the numbers that the folded light in TOI-7356.91_transit.svg is drawn with
- [TOI-7356.01_folded-light.csv](TOI-7356.01_folded-light.csv), [TOI-7356.01_transits.csv](TOI-7356.01_transits.csv): folded light curve and individual transits
- [TOI-7356.91_folded-light.csv](TOI-7356.91_folded-light.csv), [TOI-7356.91_transits.csv](TOI-7356.91_transits.csv): folded light curve and individual transits
- [TOI-7356_TIC-402992891_light-curve-files.csv](TOI-7356_TIC-402992891_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
