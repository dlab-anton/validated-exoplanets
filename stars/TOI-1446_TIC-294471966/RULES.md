# Rules and full measurements: TOI-1446

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1446.01 |
|---|---|
| Period (days) | 6.3170069 ± 0.0000086 |
| Middle of a transit (BJD, TDB) | 2458689.3672 +0.0012 −0.0018 |
| Length of the transit (hours) | 2.466 +0.069 −0.049 |
| Depth (parts per million) | 631 ± 39 |
| Radius (Earth radii) | 2.10 ± 0.13 |
| Size of the orbit (AU) | 0.0651 ± 0.0015 |
| Equilibrium temperature, no reflection (K) | 890 ± 14 |
| Transits measured | 42 |
| Public TRICERATOPS alone (FPP) | FPP 3.2 %, NFPP 0.0013 %; without 382 pixel-excluded neighbours FPP 3.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.88 % |
| With all additions (FPP) | 0.44 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-1446: 0.819 ± 0.038 solar radii, 0.915 ± 0.066 solar masses, 5206 ± 111 K, 133.50 ± 0.18 parsecs away, TESS magnitude 10.75, right ascension 302.00139, declination 51.36191 degrees (epoch 2000).

Names of this star: TOI-1446, KIC 12485507, TIC 294471966, Gaia DR3 and DR4 2088369302991968128, 2MASS J20080033+5121429, WISE J200800.34+512142.6, TYC 3571-00199-1, TYC 3571-199-1, APASS 55748253, Gaia DR2 2088369302991968128, UCAC4 707-069597. Also written: TOI1446, KIC-12485507, KIC12485507, TIC-294471966, TIC294471966.

Names of the planet: TOI-1446.01, KIC 12485507.01, TIC 294471966.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.44 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1446.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 46 transits of which at least half was watched, 42 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.8 times, with the measured noise; 22.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 9 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 3.2 per cent of searches, from 50 orbits (39 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.25, permutation p 0.043 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9991, all other stars together 0.00092, from 12 sectors. The likeliest other one is 2088369302991968256, 5.8 arcsec away, with 0.00075; it would need an eclipse of 97.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9991, all other stars together 0.00092, from 12 sectors. The likeliest other one is 2088369302991968256, 5.8 arcsec away, with 0.00075; it would need an eclipse of 97.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.35 to 4.3 g/cm3, and this one has 2.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0044 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00025 that the period is another one. The equation alone says 1.9e-66. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0047 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.10 Earth radii, with its error up to 2.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-13 (10.5281/zenodo.25156201) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.12 (limit 0.015), NFPP 0.0213 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.977331 (limit 0.5). I use 9 newer TESS sectors (12 to 42 transits, signal-to-noise ratio 5.2 to 16.8), pixel images excluding 72 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 12 sources before the first publication on 2026-12-13 (10.5281/zenodo.25156201) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1446.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1446_TIC-294471966.json](TOI-1446_TIC-294471966.json): machine-readable summary
- [TOI-1446.01_transit_folded_light.csv](TOI-1446.01_transit_folded_light.csv): the numbers that the folded light in TOI-1446.01_transit.svg is drawn with
- [TOI-1446.01_folded-light.csv](TOI-1446.01_folded-light.csv), [TOI-1446.01_transits.csv](TOI-1446.01_transits.csv): folded light curve and individual transits
- [TOI-1446_TIC-294471966_light-curve-files.csv](TOI-1446_TIC-294471966_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
