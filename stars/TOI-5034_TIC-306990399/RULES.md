# Rules and full measurements: TOI-5034

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5034.01 | TOI-5034.91 |
|---|---|---|
| Period (days) | 8.703955 +0.000024 −0.000019 | 13.375303 ± 0.000033 |
| Middle of a transit (BJD, TDB) | 2458628.5787 +0.0047 −0.0061 | 2458631.5295 ± 0.0057 |
| Length of the transit (hours) | 3.204 ± 0.092 | 3.48 +0.10 −0.08 |
| Depth (parts per million) | 2136 ± 125 | 1871 ± 126 |
| Radius (Earth radii) | 3.59 ± 0.16 | 3.36 ± 0.19 |
| Size of the orbit (AU) | 0.0778 ± 0.0017 | 0.1045 ± 0.0023 |
| Equilibrium temperature, no reflection (K) | 782 ± 14 | 675 ± 12 |
| Transits measured | 19 | 17 |
| Public TRICERATOPS alone (FPP) | FPP 2.1 %, NFPP 0.47 %; without 364 pixel-excluded neighbours FPP 1.6 %, NFPP below 0.0001 % | FPP 0.91 %, NFPP 0.061 %; without 364 pixel-excluded neighbours FPP 0.84 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.66 % | 0.31 % |
| With all additions (FPP) | 0.43 % | 0.18 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-5034: 0.771 ± 0.037 solar radii, 0.848 ± 0.060 solar masses, 5146 ± 119 K, 216.32 ± 0.53 parsecs away, TESS magnitude 12.06, right ascension 266.94952, declination -62.52745 degrees (epoch 2000).

Names of this star: TOI-5034, TIC 306990399, Gaia DR3 and DR4 5909772233623309568, 2MASS J17474790-6231387, WISE J174747.91-623138.8, APASS 31544768, Gaia DR2 5909772233623309568, UCAC4 138-179454. Also written: TOI5034, TIC-306990399, TIC306990399.

Names of the planets: TOI-5034.01, TIC 306990399.01; TOI-5034.91, TIC 306990399.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.43 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.18 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5034.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits of which at least half was watched, 19 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 18.4 times, with the measured noise; 25.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 9 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 98.8 per cent of searches, from 28 orbits (19 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.14, permutation p 0.73 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9981, all other stars together 0.0019, from 9 sectors. The likeliest other one is 5909772229320169472, 12.9 arcsec away, with 0.0012; it would need an eclipse of 36.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9981, all other stars together 0.0019, from 9 sectors. The likeliest other one is 5909772229320169472, 12.9 arcsec away, with 0.0012; it would need an eclipse of 36.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.073 to 2.5 g/cm3, and this one has 2.6. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0043 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00028 that the period is another one. The equation alone says 5e-62. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0046 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.59 Earth radii, with its error up to 3.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-5034.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 17 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.9 times, with the measured noise; 22.1 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 8 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 24.4 per cent of searches, from 24 orbits (9 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.09, permutation p 0.24 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9992, all other stars together 0.00083, from 9 sectors. The likeliest other one is 5909772229320169472, 12.9 arcsec away, with 0.00063; it would need an eclipse of 31.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9992, all other stars together 0.00083, from 9 sectors. The likeliest other one is 5909772229320169472, 12.9 arcsec away, with 0.00063; it would need an eclipse of 31.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.31 to 3.3 g/cm3, and this one has 2.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00025 that the period is another one. The equation alone says 5.2e-35. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0019 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.36 Earth radii, with its error up to 3.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-06 (10.5281/zenodo.24891547) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-06 (10.5281/zenodo.24891547) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 11 sources before the first publication on 2026-12-06 (10.5281/zenodo.24891547) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5034.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-5034.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5034_TIC-306990399.json](TOI-5034_TIC-306990399.json): machine-readable summary
- [TOI-5034.01_transit_folded_light.csv](TOI-5034.01_transit_folded_light.csv): the numbers that the folded light in TOI-5034.01_transit.svg is drawn with
- [TOI-5034.91_transit_folded_light.csv](TOI-5034.91_transit_folded_light.csv): the numbers that the folded light in TOI-5034.91_transit.svg is drawn with
- [TOI-5034.01_folded-light.csv](TOI-5034.01_folded-light.csv), [TOI-5034.01_transits.csv](TOI-5034.01_transits.csv): folded light curve and individual transits
- [TOI-5034.91_folded-light.csv](TOI-5034.91_folded-light.csv), [TOI-5034.91_transits.csv](TOI-5034.91_transits.csv): folded light curve and individual transits
- [TOI-5034_TIC-306990399_light-curve-files.csv](TOI-5034_TIC-306990399_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
