# Rules and full measurements: TOI-4631

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4631.01 |
|---|---|
| Period (days) | 33.635673 ± 0.000077 |
| Middle of a transit (BJD, TDB) | 2458705.6897 ± 0.0027 |
| Length of the transit (hours) | 3.913 ± 0.071 |
| Depth (parts per million) | 721 ± 42 |
| Radius (Earth radii) | 2.36 ± 0.15 |
| Size of the orbit (AU) | 0.2030 ± 0.0054 |
| Equilibrium temperature, no reflection (K) | 549 ± 10 |
| Transits measured | 4 |
| Public TRICERATOPS alone (FPP) | FPP 2 %, NFPP below 0.0001 %; without 28 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.34 % |
| With all additions (FPP) | 0.26 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4631: 0.837 ± 0.039 solar radii, 0.978 ± 0.087 solar masses, 5611 ± 137 K, 62.172 ± 0.042 parsecs away, TESS magnitude 8.76, right ascension 137.52386, declination 75.61088 degrees (epoch 2000).

Names of this star: TOI-4631, HD 77657, HIP 45012, TIC 313006381, Gaia DR3 and DR4 1124605373636185600, 2MASS J09100567+7536392, WISE J091005.87+753639.1, TYC 4541-02721-1, TYC 4541-2721-1, APASS 60802965, Gaia DR2 1124605373636185600, UCAC4 829-011839. Also written: TOI4631, HD-77657, HD77657, HIP-45012, HIP45012, TIC-313006381, TIC313006381.

Names of the planet: TOI-4631.01, TIC 313006381.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.26 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4631.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 18.4 times, with the measured noise; 27.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 3.3 minutes later than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 30.5 per cent of searches, from 7 orbits (7 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.9e-05, from 4 sectors. The likeliest other one is 1124605407996023936, 17.8 arcsec away, with 1.9e-05; it would need an eclipse of 41.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.9e-05, from 4 sectors. The likeliest other one is 1124605407996023936, 17.8 arcsec away, with 1.9e-05; it would need an eclipse of 41.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.65 to 5.7 g/cm3, and this one has 2.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0026 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00027 that the period is another one. The equation alone says 1.4e-06. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0029 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 4.4e-09 with the neighbours' light counted right (the larger of the two; 7.5e-12 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.36 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 62 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4631.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4631_TIC-313006381.json](TOI-4631_TIC-313006381.json): machine-readable summary
- [TOI-4631.01_transit_folded_light.csv](TOI-4631.01_transit_folded_light.csv): the numbers that the folded light in TOI-4631.01_transit.svg is drawn with
- [TOI-4631.01_folded-light.csv](TOI-4631.01_folded-light.csv), [TOI-4631.01_transits.csv](TOI-4631.01_transits.csv): folded light curve and individual transits
- [TOI-4631_TIC-313006381_light-curve-files.csv](TOI-4631_TIC-313006381_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
