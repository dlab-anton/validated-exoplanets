# Rules and full measurements: TOI-6646

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6646.01 |
|---|---|
| Period (days) | 17.75135 ± 0.00013 |
| Middle of a transit (BJD, TDB) | 2459018.1038 ± 0.0050 |
| Length of the transit (hours) | 5.76 ± 0.18 |
| Depth (parts per million) | 1321 ± 141 |
| Radius (Earth radii) | 5.12 ± 0.37 |
| Size of the orbit (AU) | 0.1486 ± 0.0038 |
| Equilibrium temperature, no reflection (K) | 1004 ± 25 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 3.7 %, NFPP below 0.0001 %; without 546 pixel-excluded neighbours FPP 3.7 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.4 % |
| With all additions (FPP) | 0.72 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6646: 1.383 ± 0.068 solar radii, 1.39 ± 0.12 solar masses, 6825 ± 243 K, 189.68 ± 0.41 parsecs away, TESS magnitude 9.56, right ascension 280.88235, declination 20.56071 degrees (epoch 2000.0).

Names of this star: TOI-6646, HD 349266, TIC 346855283, Gaia DR3 and DR4 4530940019094471936, 2MASS J18433176+2033385, WISE J184331.76+203338.4, TYC 1591-00107-1, TYC 1591-107-1, GSC 01591-00107, Gaia DR1 4530940014788538624, Gaia DR2 4530940019094471936, UCAC4 553-074866. Also written: TOI6646, HD-349266, HD349266, TIC-346855283, TIC346855283.

Names of the planet: TOI-6646.01, TIC 346855283.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.72 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6646.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.2 times, with the measured noise; 32.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 12.0 minutes earlier than halfway between the odd ones, 0.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 9.3 per cent of searches, from 7 orbits (2 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | 91 neighbours excluded, 1 not, 1 could not be tested; the odds count those that are left, and give them 1e-06 (1e-06 with the neighbours' light counted right, the larger of the two; 2.5e-09 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 5.67 arcsec, 0.7 sigma; a pixel is 19.7 arcsec wide. Single sectors scatter 2.9 times wider than their errors, which is counted | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.041 to 0.96 g/cm3, and this one has 0.74 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0072 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00055 that the period is another one. The equation alone says 5e-11. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0076 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 1e-06 with the neighbours' light counted right (the larger of the two; 2.5e-09 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 5.12 Earth radii, with its error up to 5.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 56 times in a row. It is left alone for 4 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6646.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6646_TIC-346855283.json](TOI-6646_TIC-346855283.json): machine-readable summary
- [TOI-6646.01_transit_folded_light.csv](TOI-6646.01_transit_folded_light.csv): the numbers that the folded light in TOI-6646.01_transit.svg is drawn with
- [TOI-6646.01_folded-light.csv](TOI-6646.01_folded-light.csv), [TOI-6646.01_transits.csv](TOI-6646.01_transits.csv): folded light curve and individual transits
- [TOI-6646_TIC-346855283_light-curve-files.csv](TOI-6646_TIC-346855283_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
