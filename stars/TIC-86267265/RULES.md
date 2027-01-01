# Rules and full measurements: TIC 86267265

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 86267265.91 | TIC 86267265.92 |
|---|---|---|
| Period (days) | 7.270778 ± 0.000031 | 4.025045 ± 0.000031 |
| Middle of a transit (BJD, TDB) | 2458843.3863 ± 0.0036 | 2458844.9959 ± 0.0075 |
| Length of the transit (hours) | 2.819 ± 0.094 | 2.15 +0.14 −0.18 |
| Depth (parts per million) | 1844 ± 150 | 821 ± 127 |
| Radius (Earth radii) | 3.00 ± 0.17 | 1.97 ± 0.19 |
| Size of the orbit (AU) | 0.0657 ± 0.0018 | 0.0446 ± 0.0013 |
| Equilibrium temperature, no reflection (K) | 732 ± 17 | 888 ± 20 |
| Transits measured | 17 | 30 |
| Public TRICERATOPS alone (FPP) | FPP 1.6 %, NFPP 0.49 %; without 28 pixel-excluded neighbours FPP 1.1 %, NFPP below 0.0001 % | FPP 5.8 %, NFPP 1.55 %; without 28 pixel-excluded neighbours FPP 4.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.37 % | 1.6 % |
| With all additions (FPP) | 0.2 % | 0.86 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TIC 86267265: 0.690 ± 0.034 solar radii, 0.735 ± 0.067 solar masses, 4688 ± 121 K, 183.05 ± 0.37 parsecs away, TESS magnitude 12.23, right ascension 140.30955, declination 64.64443 degrees (epoch 2000.0).

Names of this star: TIC 86267265, Gaia DR3 and DR4 1067485675853881216, 2MASS J09211429+6438400, WISE J092114.24+643839.5, APASS 59233642, Gaia DR2 1067485675853881216, SDSS DR9 1237663915736170565, UCAC4 774-030278. Also written: TIC-86267265, TIC86267265.

Names of the planets: TIC 86267265.91; TIC 86267265.92.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.2 % | the same |
| without any one of the 24 rules | | the same |

**Signal 92: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.86 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 86267265.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 20 transits of which at least half was watched, 17 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.1 times, with the measured noise; 18.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 2.8 per cent of searches, from 21 orbits (17 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.21, permutation p 0.84 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 5.6e-06, from 6 sectors. The likeliest other one is 1067485675853882496, 42.3 arcsec away, with 5.6e-06; it would need an eclipse of 15.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 5.6e-06, from 6 sectors. The likeliest other one is 1067485675853882496, 42.3 arcsec away, with 5.6e-06; it would need an eclipse of 15.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.21 to 3.4 g/cm3, and this one has 3.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.002 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00052 that the period is another one. The equation alone says 2.6e-30. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0021 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.00 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 19 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

**TIC 86267265.92: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 32 transits of which at least half was watched, 30 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 7.0 times, with the measured noise; 9.5 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 59.0 per cent of searches, from 34 orbits (29 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.20, permutation p 0.84 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 9.2e-07, from 6 sectors. The likeliest other one is 1067485675853882496, 42.3 arcsec away, with 9.2e-07; it would need an eclipse of 6.86 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 9.2e-07, from 6 sectors. The likeliest other one is 1067485675853882496, 42.3 arcsec away, with 9.2e-07; it would need an eclipse of 6.86 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.055 to 6.8 g/cm3, and this one has 3.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0086 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0017 that the period is another one. The equation alone says 3.7e-05. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0087 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.97 Earth radii, with its error up to 2.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 19 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 86267265.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 86267265.92: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-86267265.json](TIC-86267265.json): machine-readable summary
- [TIC-86267265.91_transit_folded_light.csv](TIC-86267265.91_transit_folded_light.csv): the numbers that the folded light in TIC-86267265.91_transit.svg is drawn with
- [TIC-86267265.92_transit_folded_light.csv](TIC-86267265.92_transit_folded_light.csv): the numbers that the folded light in TIC-86267265.92_transit.svg is drawn with
- [TIC-86267265.91_folded-light.csv](TIC-86267265.91_folded-light.csv), [TIC-86267265.91_transits.csv](TIC-86267265.91_transits.csv): folded light curve and individual transits
- [TIC-86267265.92_folded-light.csv](TIC-86267265.92_folded-light.csv), [TIC-86267265.92_transits.csv](TIC-86267265.92_transits.csv): folded light curve and individual transits
- [TIC-86267265_light-curve-files.csv](TIC-86267265_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
