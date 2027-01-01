# Rules and full measurements: TOI-6819

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6819.01 |
|---|---|
| Period (days) | 8.546840 ± 0.000013 |
| Middle of a transit (BJD, TDB) | 2459040.5987 ± 0.0020 |
| Length of the transit (hours) | 4.470 ± 0.078 |
| Depth (parts per million) | 2160 ± 76 |
| Radius (Earth radii) | 6.55 ± 0.41 |
| Size of the orbit (AU) | 0.0864 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 1124 ± 19 |
| Transits measured | 16 |
| Public TRICERATOPS alone (FPP) | FPP 4.8 %, NFPP below 0.0001 %; without 31 pixel-excluded neighbours FPP 4.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.3 % |
| With all additions (FPP) | 1.4 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6819: 1.402 ± 0.063 solar radii, 1.167 ± 0.081 solar masses, 5789 ± 132 K, 387.1 ± 1.6 parsecs away, TESS magnitude 11.47, right ascension 1.99393, declination -68.22669 degrees (epoch 2000.0).

Names of this star: TOI-6819, TIC 327917279, Gaia DR3 and DR4 4706392486845612416, 2MASS J00075855-6813359, WISE J000758.49-681335.9, WISE J000758.52-681335.9, APASS 31996608, DENIS J000758.5-681336, Gaia DR2 4706392486845612416, PPMX J000758.5-681336, RAVE J000758.6-681336, UCAC2 2063186, UCAC3 44-270, UCAC4 109-000116, USNO-B1.0 0217-00000753, WISEA J000758.52-681335.9. Also written: TOI6819, TIC-327917279, TIC327917279.

Names of the planet: TOI-6819.01, TIC 327917279.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.4 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6819.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 17 transits of which at least half was watched, 16 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 31.0 times, with the measured noise; 44.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 3.2 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 95.8 per cent of searches, from 22 orbits (16 orbits at its phase). Exact interval 0.933 to 0.97523 after 1200 shifts. At phase 0.5 the dip in the transit-protected TESS SPOC light is -3.4 ± 48.7 ppm (-0.07 formal sigma, -0.19 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.21, permutation p 0.84 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.5e-06, from 7 sectors. The likeliest other one is 4706392589925086720, 38.0 arcsec away, with 2.5e-06; it would need an eclipse of 72.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.5e-06, from 7 sectors. The likeliest other one is 4706392589925086720, 38.0 arcsec away, with 2.5e-06; it would need an eclipse of 72.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.15 to 1 g/cm3, and this one has 0.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 8.7e-05 that the period is another one. The equation alone says 4.9e-64. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.016. That is above the limit, but published validations ask it of the mean of 20 runs (Collier et al. 2026) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 6.55 Earth radii, with its error up to 6.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6819.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6819_TIC-327917279.json](TOI-6819_TIC-327917279.json): machine-readable summary
- [TOI-6819.01_transit_folded_light.csv](TOI-6819.01_transit_folded_light.csv): the numbers that the folded light in TOI-6819.01_transit.svg is drawn with
- [TOI-6819.01_folded-light.csv](TOI-6819.01_folded-light.csv), [TOI-6819.01_transits.csv](TOI-6819.01_transits.csv): folded light curve and individual transits
- [TOI-6819_TIC-327917279_light-curve-files.csv](TOI-6819_TIC-327917279_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
