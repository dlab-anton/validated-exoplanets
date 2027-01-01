# Rules and full measurements: TOI-678

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-678.01 | TOI-678.91 |
|---|---|---|
| Period (days) | 11.329892 ± 0.000013 | 6.562263 ± 0.000031 |
| Middle of a transit (BJD, TDB) | 2458391.0532 ± 0.0019 | 2458389.0787 ± 0.0061 |
| Length of the transit (hours) | 4.186 ± 0.051 | 3.34 +0.16 −0.19 |
| Depth (parts per million) | 904 ± 35 | 257 ± 30 |
| Radius (Earth radii) | 3.15 +0.14 −0.12 | 1.67 ± 0.13 |
| Size of the orbit (AU) | 0.0990 ± 0.0025 | 0.0689 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 873 ± 17 | 1047 ± 21 |
| Transits measured | 38 | 60 |
| Public TRICERATOPS alone (FPP) | FPP 0.64 %, NFPP 0.18 %; without 111 pixel-excluded neighbours FPP 0.47 %, NFPP below 0.0001 % | FPP 7.4 %, NFPP 2.6 %; without 111 pixel-excluded neighbours FPP 4.9 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.15 % | 1.8 % |
| With all additions (FPP) | 0.084 % | 0.87 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-678: 1.035 ± 0.050 solar radii, 1.008 ± 0.086 solar masses, 5600 ± 149 K, 206.50 ± 0.43 parsecs away, TESS magnitude 10.92, right ascension 109.33097, declination -55.59824 degrees (epoch 2000).

Names of this star: TOI-678, TIC 294395926, Gaia DR3 and DR4 5490097505810081024, 2MASS J07171942-5535536, WISE J071719.39-553552.9, TYC 8554-01929-1, TYC 8554-1929-1, APASS 27352884, Gaia DR2 5490097505810081024, UCAC4 173-011223. Also written: TOI678, TIC-294395926, TIC294395926.

Names of the planets: TOI-678.01, TIC 294395926.01; TOI-678.91, TIC 294395926.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.084 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.87 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-678.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 44 transits of which at least half was watched, 38 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 27.8 times, with the measured noise; 37.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 20 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 20.1 per cent of searches, from 52 orbits (35 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.08, permutation p 0.62 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9997, all other stars together 0.00026, from 21 sectors. The likeliest other one is 5490097716265288064, 19.3 arcsec away, with 0.00014; it would need an eclipse of 30 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9997, all other stars together 0.00026, from 21 sectors. The likeliest other one is 5490097716265288064, 19.3 arcsec away, with 0.00014; it would need an eclipse of 30 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.19 to 1.5 g/cm3, and this one has 1.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00084 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 8e-05 that the period is another one. The equation alone says 1.7e-123. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.001 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.15 Earth radii, with its error up to 3.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25125197) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.12 (limit 0.015), NFPP 0.0579 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.818411 (limit 0.5). I use 15 newer TESS sectors (11 to 38 transits, signal-to-noise ratio 18.4 to 27.8), pixel images excluding 27 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 16 sources before the first publication on 2026-12-12 (10.5281/zenodo.25125197) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-678.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 63 transits of which at least half was watched, 60 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 9.1 times, with the measured noise; 12.0 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.0 minutes earlier than halfway between the odd ones, 1.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 79.6 per cent of searches, from 82 orbits (68 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.02, permutation p 0.36 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00015, from 21 sectors. The likeliest other one is 5490097716265288064, 19.3 arcsec away, with 5.6e-05; it would need an eclipse of 8.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00015, from 21 sectors. The likeliest other one is 5490097716265288064, 19.3 arcsec away, with 5.6e-05; it would need an eclipse of 8.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.03 to 2.3 g/cm3, and this one has 1.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0087 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0013 that the period is another one. The equation alone says 3.5e-12. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0089 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.67 Earth radii, with its error up to 1.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-12 (10.5281/zenodo.25125197) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-12 (10.5281/zenodo.25125197) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 16 sources before the first publication on 2026-12-12 (10.5281/zenodo.25125197) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-678.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-678.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-678_TIC-294395926.json](TOI-678_TIC-294395926.json): machine-readable summary
- [TOI-678.01_transit_folded_light.csv](TOI-678.01_transit_folded_light.csv): the numbers that the folded light in TOI-678.01_transit.svg is drawn with
- [TOI-678.91_transit_folded_light.csv](TOI-678.91_transit_folded_light.csv): the numbers that the folded light in TOI-678.91_transit.svg is drawn with
- [TOI-678.01_folded-light.csv](TOI-678.01_folded-light.csv), [TOI-678.01_transits.csv](TOI-678.01_transits.csv): folded light curve and individual transits
- [TOI-678.91_folded-light.csv](TOI-678.91_folded-light.csv), [TOI-678.91_transits.csv](TOI-678.91_transits.csv): folded light curve and individual transits
- [TOI-678_TIC-294395926_light-curve-files.csv](TOI-678_TIC-294395926_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
