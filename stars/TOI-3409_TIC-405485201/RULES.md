# Rules and full measurements: TOI-3409

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-3409.01 |
|---|---|
| Period (days) | 7.760338 ± 0.000012 |
| Middle of a transit (BJD, TDB) | 2458525.6552 ± 0.0031 |
| Length of the transit (hours) | 3.832 ± 0.067 |
| Depth (parts per million) | 2105 ± 92 |
| Radius (Earth radii) | 5.14 +0.26 −0.22 |
| Size of the orbit (AU) | 0.0801 ± 0.0019 |
| Equilibrium temperature, no reflection (K) | 1087 ± 19 |
| Transits measured | 13 |
| Public TRICERATOPS alone (FPP) | FPP 2.8 %, NFPP below 0.0001 %; without 38 pixel-excluded neighbours FPP 2.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.3 % |
| With all additions (FPP) | 0.76 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-3409: 1.111 ± 0.051 solar radii, 1.135 ± 0.090 solar masses, 6057 ± 138 K, 364.7 ± 1.5 parsecs away, TESS magnitude 11.75, right ascension 143.73208, declination -12.25040 degrees (epoch 2000).

Names of this star: TOI-3409, TIC 405485201, Gaia DR3 and DR4 5691777281560750208, 2MASS J09345571-1215015, WISE J093455.68-121501.5, TYC 5469-01026-1, TYC 5469-1026-1, APASS 5991548, Gaia DR2 5691777281560750208, UCAC4 389-050168. Also written: TOI3409, TIC-405485201, TIC405485201.

Names of the planet: TOI-3409.01, TIC 405485201.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.76 % | the same |
| without any one of the 22 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-3409.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 14 transits of which at least half was watched, 13 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 23.0 times, with the measured noise; 30.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 14.4 per cent of searches, from 16 orbits (13 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.6e-23, from 5 sectors. The likeliest other one is 5691777251495848064, 61.1 arcsec away, with 8.5e-24; it would need an eclipse of 32.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.6e-23, from 5 sectors. The likeliest other one is 5691777251495848064, 61.1 arcsec away, with 8.5e-24; it would need an eclipse of 32.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.17 to 1.4 g/cm3, and this one has 1.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0076 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00015 that the period is another one. The equation alone says 5.5e-56. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0084 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 5.14 Earth radii, with its error up to 5.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 64 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-3409.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-3409_TIC-405485201.json](TOI-3409_TIC-405485201.json): machine-readable summary
- [TOI-3409.01_transit_folded_light.csv](TOI-3409.01_transit_folded_light.csv): the numbers that the folded light in TOI-3409.01_transit.svg is drawn with
- [TOI-3409.01_folded-light.csv](TOI-3409.01_folded-light.csv), [TOI-3409.01_transits.csv](TOI-3409.01_transits.csv): folded light curve and individual transits
- [TOI-3409_TIC-405485201_light-curve-files.csv](TOI-3409_TIC-405485201_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
