# Rules and full measurements: TOI-1692

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1692.01 | TOI-1692.02 |
|---|---|---|
| Period (days) | 17.728757 ± 0.000025 | 32.207922 ± 0.000032 |
| Middle of a transit (BJD, TDB) | 2458696.7458 ± 0.0016 | 2458686.8297 ± 0.0011 |
| Length of the transit (hours) | 6.576 ± 0.051 | 7.591 ± 0.042 |
| Depth (parts per million) | 1275 ± 28 | 2651 ± 39 |
| Radius (Earth radii) | 5.31 ± 0.18 | 7.42 +0.33 −0.23 |
| Size of the orbit (AU) | 0.1439 ± 0.0033 | 0.2177 ± 0.0049 |
| Equilibrium temperature, no reflection (K) | 986 ± 20 | 801 ± 16 |
| Transits measured | 42 | 22 |
| Public TRICERATOPS alone (FPP) | FPP 2.6 %, NFPP below 0.0001 %; without 46 pixel-excluded neighbours FPP 2.6 %, NFPP below 0.0001 % | FPP 0.95 %, NFPP below 0.0001 %; without 46 pixel-excluded neighbours FPP 0.95 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.1 % | 0.43 % |
| With all additions (FPP) | 0.86 % | 0.053 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-1692: 1.436 ± 0.067 solar radii, 1.31 ± 0.10 solar masses, 6466 ± 159 K, 331.7 ± 1.2 parsecs away, TESS magnitude 10.74, right ascension 279.46449, declination 78.61113 degrees (epoch 2000).

Names of this star: TOI-1692, TIC 288636342, Gaia DR3 2294040679602868736, Gaia DR4 2294040683899770752, 2MASS J18375149+7836401, WISE J183751.46+783640.0, TYC 4574-00518-1, TYC 4574-518-1, APASS 60724789, Gaia DR2 2294040679602868736, SDSS DR9 1237663268797153404, UCAC4 844-014237. Also written: TOI1692, TIC-288636342, TIC288636342.

Names of the planets: TOI-1692.01, TIC 288636342.01; TOI-1692.02, TIC 288636342.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.86 % | the same |
| without any one of the 24 rules | | the same |

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.053 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1692.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 43 transits of which at least half was watched, 42 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 51.8 times, with the measured noise; 77.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 30 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.7 minutes later than halfway between the odd ones, 0.2 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 74.8 per cent of searches, from 62 orbits (38 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.01, permutation p 0.44 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9994, all other stars together 0.00055, from 30 sectors. The likeliest other one is 2294040683898674560, 7.4 arcsec away, with 0.00053; it would need an eclipse of 34.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9994, all other stars together 0.00055, from 30 sectors. The likeliest other one is 2294040683898674560, 7.4 arcsec away, with 0.00053; it would need an eclipse of 34.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.13 to 0.59 g/cm3, and this one has 0.62. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0086 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 3e-05 that the period is another one. The equation alone says 2e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 5.31 Earth radii, with its error up to 5.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-16 (10.5281/zenodo.25306768) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.03 (limit 0.015), NFPP 0.00777 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.957292 (limit 0.5). I use 25 newer TESS sectors (13 to 42 transits, signal-to-noise ratio 7.8 to 51.8), pixel images excluding 6 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-16 (10.5281/zenodo.25306768) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 8 times in a row. It is left alone for 10 more minutes | a duty of whoever publishes |

**TOI-1692.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits of which at least half was watched, 22 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 79.6 times, with the measured noise; 123.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 22 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.7 minutes earlier than halfway between the odd ones, 1.4 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 71.3 per cent of searches, from 32 orbits (26 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.08, permutation p 0.26 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9995, all other stars together 0.00051, from 22 sectors. The likeliest other one is 2294040683898674560, 7.4 arcsec away, with 0.00047; it would need an eclipse of 71.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9995, all other stars together 0.00051, from 22 sectors. The likeliest other one is 2294040683898674560, 7.4 arcsec away, with 0.00047; it would need an eclipse of 71.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.46 to 0.73 g/cm3, and this one has 0.62 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00053 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 1.3e-05 that the period is another one. The equation alone says 8.8e-126. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.00091 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 7.42 Earth radii, with its error up to 7.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-16 (10.5281/zenodo.25306768) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.954843 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 17 sources before the first publication on 2026-12-16 (10.5281/zenodo.25306768) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 8 times in a row. It is left alone for 10 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1692.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-1692.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1692_TIC-288636342.json](TOI-1692_TIC-288636342.json): machine-readable summary
- [TOI-1692.01_transit_folded_light.csv](TOI-1692.01_transit_folded_light.csv): the numbers that the folded light in TOI-1692.01_transit.svg is drawn with
- [TOI-1692.02_transit_folded_light.csv](TOI-1692.02_transit_folded_light.csv): the numbers that the folded light in TOI-1692.02_transit.svg is drawn with
- [TOI-1692.01_folded-light.csv](TOI-1692.01_folded-light.csv), [TOI-1692.01_transits.csv](TOI-1692.01_transits.csv): folded light curve and individual transits
- [TOI-1692.02_folded-light.csv](TOI-1692.02_folded-light.csv), [TOI-1692.02_transits.csv](TOI-1692.02_transits.csv): folded light curve and individual transits
- [TOI-1692_TIC-288636342_light-curve-files.csv](TOI-1692_TIC-288636342_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
