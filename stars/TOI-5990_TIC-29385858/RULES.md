# Rules and full measurements: TOI-5990

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5990.01 |
|---|---|
| Period (days) | 38.94489 ± 0.00037 |
| Middle of a transit (BJD, TDB) | 2459716.8502 +0.0053 −0.0065 |
| Length of the transit (hours) | 5.29 +0.42 −0.23 |
| Depth (parts per million) | 547 ± 61 |
| Radius (Earth radii) | 2.35 ± 0.21 |
| Size of the orbit (AU) | 0.2257 ± 0.0058 |
| Equilibrium temperature, no reflection (K) | 568 ± 10 |
| Transits measured | 4 |
| Public TRICERATOPS alone (FPP) | FPP 3.2 %, NFPP 0.27 %; without 37 pixel-excluded neighbours FPP 2.9 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.71 % |
| With all additions (FPP) | 0.4 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5990: 0.991 ± 0.046 solar radii, 1.005 ± 0.081 solar masses, 5618 ± 129 K, 102.06 ± 0.11 parsecs away, TESS magnitude 9.43, right ascension 238.91498, declination 40.13703 degrees (epoch 2000).

Names of this star: TOI-5990, TIC 29385858, Gaia DR3 and DR4 1382931404334144128, 2MASS J15553958+4008133, WISE J155539.63+400813.3, TYC 3057-00861-1, TYC 3057-861-1, APASS 51635167, Gaia DR2 1382931404334144128, UCAC4 651-055501. Also written: TOI5990, TIC-29385858, TIC29385858.

Names of the planet: TOI-5990.01, TIC 29385858.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.4 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5990.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.6 times, with the measured noise; 18.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.0 minutes later than halfway between the odd ones, 1.0 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | 2 orbits cover enough of the phase, too few to ask whether a dip comes back, so only its strength counts: the strongest dip outside the transits has 3.6 sigma, the limit is 5 (2 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is -0.4 ± 36.7 ppm (-0.01 formal sigma, -0.09 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.17, permutation p 0.12 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 4.4e-05, from 4 sectors. The likeliest other one is 1382931369974404992, 42.7 arcsec away, with 3.8e-05; it would need an eclipse of 35.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 4.4e-05, from 4 sectors. The likeliest other one is 1382931369974404992, 42.7 arcsec away, with 3.8e-05; it would need an eclipse of 35.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.021 to 3 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.004 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0026 that the period is another one. The equation alone says 0.0013. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0042 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.35 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but the auto-fpp catalogue doubts it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 73 times in a row. It is left alone for 3 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5990.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5990_TIC-29385858.json](TOI-5990_TIC-29385858.json): machine-readable summary
- [TOI-5990.01_transit_folded_light.csv](TOI-5990.01_transit_folded_light.csv): the numbers that the folded light in TOI-5990.01_transit.svg is drawn with
- [TOI-5990.01_folded-light.csv](TOI-5990.01_folded-light.csv), [TOI-5990.01_transits.csv](TOI-5990.01_transits.csv): folded light curve and individual transits
- [TOI-5990_TIC-29385858_light-curve-files.csv](TOI-5990_TIC-29385858_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/b70e365ddd63/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-01: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
