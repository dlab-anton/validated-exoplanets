# Rules and full measurements: TOI-4586

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4586.01 |
|---|---|
| Period (days) | 5.390943 ± 0.000031 |
| Middle of a transit (BJD, TDB) | 2458683.7483 +0.0035 −0.0042 |
| Length of the transit (hours) | 2.53 +0.13 −0.16 |
| Depth (parts per million) | 570 ± 60 |
| Radius (Earth radii) | 2.08 ± 0.18 |
| Size of the orbit (AU) | 0.0590 ± 0.0015 |
| Equilibrium temperature, no reflection (K) | 1000 ± 18 |
| Transits measured | 18 |
| Public TRICERATOPS alone (FPP) | FPP 5.2 %, NFPP below 0.0001 %; without 20 pixel-excluded neighbours FPP 5.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.6 % |
| With all additions (FPP) | 0.81 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4586: 0.868 ± 0.040 solar radii, 0.931 ± 0.077 solar masses, 5402 ± 125 K, 150.20 ± 0.27 parsecs away, TESS magnitude 10.74, right ascension 164.52443, declination 59.43020 degrees (epoch 2000).

Names of this star: TOI-4586, TIC 416534875, Gaia DR3 and DR4 860603251598328320, 2MASS J10580585+5925488, WISE J105805.89+592548.7, TYC 3830-00369-1, TYC 3830-369-1, APASS 57789692, Gaia DR2 860603251598328320, UCAC4 748-047527. Also written: TOI4586, TIC-416534875, TIC416534875.

Names of the planet: TOI-4586.01, TIC 416534875.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.81 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4586.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 18 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.3 times, with the measured noise; 14.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.6 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 23.5 per cent of searches, from 21 orbits (18 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | 5 neighbours excluded, 0 not, 1 could not be tested; the odds count those that are left, and give them 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 6.36 arcsec, 1.5 sigma; a pixel is 20.3 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.062 to 4.3 g/cm3, and this one has 2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0081 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00072 that the period is another one. The equation alone says 2.8e-13. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0083 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.08 Earth radii, with its error up to 2.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 65 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4586.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4586_TIC-416534875.json](TOI-4586_TIC-416534875.json): machine-readable summary
- [TOI-4586.01_transit_folded_light.csv](TOI-4586.01_transit_folded_light.csv): the numbers that the folded light in TOI-4586.01_transit.svg is drawn with
- [TOI-4586.01_folded-light.csv](TOI-4586.01_folded-light.csv), [TOI-4586.01_transits.csv](TOI-4586.01_transits.csv): folded light curve and individual transits
- [TOI-4586_TIC-416534875_light-curve-files.csv](TOI-4586_TIC-416534875_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
