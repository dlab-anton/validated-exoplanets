# Rules and full measurements: TOI-1805

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1805.01 |
|---|---|
| Period (days) | 24.051058 +0.000071 −0.000093 |
| Middle of a transit (BJD, TDB) | 2458757.2076 +0.0040 −0.0033 |
| Length of the transit (hours) | 3.49 ± 0.11 |
| Depth (parts per million) | 1170 ± 77 |
| Radius (Earth radii) | 3.02 ± 0.20 |
| Size of the orbit (AU) | 0.1546 ± 0.0037 |
| Equilibrium temperature, no reflection (K) | 589.3 ± 9.9 |
| Transits measured | 10 |
| Public TRICERATOPS alone (FPP) | FPP 1.8 %, NFPP 0.039 %; without 25 pixel-excluded neighbours FPP 1.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.6 % |
| With all additions (FPP) | 0.35 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-1805: 0.834 ± 0.038 solar radii, 0.851 ± 0.060 solar masses, 5267 ± 114 K, 143.31 ± 0.21 parsecs away, TESS magnitude 10.79, right ascension 232.14008, declination 55.18542 degrees (epoch 2000).

Names of this star: TOI-1805, TIC 165763244, Gaia DR3 and DR4 1601127631440423424, 2MASS J15283360+5511075, WISE J152833.68+551107.2, APASS 56920486, Gaia DR2 1601127631440423424, SDSS DR9 1237668602608222213, UCAC4 726-050558. Also written: TOI1805, TIC-165763244, TIC165763244.

Names of the planet: TOI-1805.01, TIC 165763244.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.35 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1805.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 10 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.4 times, with the measured noise; 23.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 58.0 per cent of searches, from 10 orbits (5 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.28, permutation p 0.93 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9987, all other stars together 0.0013, from 8 sectors. The likeliest other one is 1601127562720946560, 6.5 arcsec away, with 0.00066; it would need an eclipse of 17.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9987, all other stars together 0.0013, from 8 sectors. The likeliest other one is 1601127562720946560, 6.5 arcsec away, with 0.00066; it would need an eclipse of 17.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.26 to 6.3 g/cm3, and this one has 2.1 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0035 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00036 that the period is another one. The equation alone says 1.6e-19. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0037 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 1.7e-40 with the neighbours' light counted right (the larger of the two; 3.6e-43 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.02 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Giacalone et al. 2021 (J/AJ/161/24/table7) FPP 0.03 (limit 0.015), NFPP 0.0014 (limit 0.001); Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.994051 (limit 0.5). I use 6 newer TESS sectors (5 to 10 transits, signal-to-noise ratio 8.8 to 16.4), pixel images excluding 8 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 59 times in a row. It is left alone for 3 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1805.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1805_TIC-165763244.json](TOI-1805_TIC-165763244.json): machine-readable summary
- [TOI-1805.01_transit_folded_light.csv](TOI-1805.01_transit_folded_light.csv): the numbers that the folded light in TOI-1805.01_transit.svg is drawn with
- [TOI-1805.01_folded-light.csv](TOI-1805.01_folded-light.csv), [TOI-1805.01_transits.csv](TOI-1805.01_transits.csv): folded light curve and individual transits
- [TOI-1805_TIC-165763244_light-curve-files.csv](TOI-1805_TIC-165763244_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
