# Rules and full measurements: TOI-2450

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2450.01 |
|---|---|
| Period (days) | 17.885240 ± 0.000013 |
| Middle of a transit (BJD, TDB) | 2458445.8817 ± 0.0013 |
| Length of the transit (hours) | 4.274 ± 0.053 |
| Depth (parts per million) | 7015 ± 170 |
| Radius (Earth radii) | 6.90 ± 0.21 |
| Size of the orbit (AU) | 0.1290 ± 0.0033 |
| Equilibrium temperature, no reflection (K) | 653 ± 13 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 2.5 %, NFPP below 0.0001 %; without 83 pixel-excluded neighbours FPP 2.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.83 % |
| With all additions (FPP) | 0.37 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-2450: 0.783 ± 0.037 solar radii, 0.942 ± 0.085 solar masses, 5497 ± 147 K, 189.22 ± 0.43 parsecs away, TESS magnitude 11.49, right ascension 77.95239, declination 6.79572 degrees (epoch 2000.0).

Names of this star: TOI-2450, TIC 408114363, Gaia DR3 and DR4 3241613136295387136, 2MASS J05114856+0647445, WISE J051148.59+064744.6, WISE J051148.59+064744.7, APASS 38133099, Gaia DR2 3241613136295387136, UCAC4 484-010090. Also written: TOI2450, TIC-408114363, TIC408114363.

Names of the planet: TOI-2450.01, TIC 408114363.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.37 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2450.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 47.2 times, with the measured noise; 71.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.8 minutes earlier than halfway between the odd ones, 0.2 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 24.1 per cent of searches, from 7 orbits (3 orbits at its phase). Exact interval 0.19794 to 0.28586 after 1200 shifts. At phase 0.5 the dip in the transit-protected TESS SPOC light is 24.4 ± 98.7 ppm (0.25 formal sigma, 0.41 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.05, permutation p 0.31 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.1e-06, from 3 sectors. The likeliest other one is 3241614613764134912, 43.9 arcsec away, with 1e-06; it would need an eclipse of 45.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.1e-06, from 3 sectors. The likeliest other one is 3241614613764134912, 43.9 arcsec away, with 1e-06; it would need an eclipse of 45.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 1.2 to 2.5 g/cm3, and this one has 2.8. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0037 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 3.7e-05 that the period is another one. The equation alone says 7.5e-17. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0058 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 6.90 Earth radii, with its error up to 7.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.98695 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar and Gemini did not answer on 31 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 135 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2450.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2450_TIC-408114363.json](TOI-2450_TIC-408114363.json): machine-readable summary
- [TOI-2450.01_transit_folded_light.csv](TOI-2450.01_transit_folded_light.csv): the numbers that the folded light in TOI-2450.01_transit.svg is drawn with
- [TOI-2450.01_folded-light.csv](TOI-2450.01_folded-light.csv), [TOI-2450.01_transits.csv](TOI-2450.01_transits.csv): folded light curve and individual transits
- [TOI-2450_TIC-408114363_light-curve-files.csv](TOI-2450_TIC-408114363_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
