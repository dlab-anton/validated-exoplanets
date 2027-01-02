# Rules and full measurements: TOI-5749

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5749.01 |
|---|---|
| Period (days) | 5.4327894 ± 0.0000042 |
| Middle of a transit (BJD, TDB) | 2458712.9950 ± 0.0011 |
| Length of the transit (hours) | 7.878 ± 0.045 |
| Depth (parts per million) | 2068 ± 25 |
| Radius (Earth radii) | 15.32 ± 0.78 |
| Size of the orbit (AU) | 0.0706 ± 0.0017 |
| Equilibrium temperature, no reflection (K) | 1980 ± 43 |
| Transits measured | 69 |
| Public TRICERATOPS alone (FPP) | FPP 0.071 %, NFPP below 0.0001 %; without 112 pixel-excluded neighbours FPP 0.071 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.043 % |
| With all additions (FPP) | below 0.0001 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5749: 3.18 ± 0.16 solar radii, 1.60 ± 0.13 solar masses, 6115 ± 187 K, 593.7 ± 3.5 parsecs away, TESS magnitude 10.78, right ascension 309.95414, declination 68.72012 degrees (epoch 2000.0).

Names of this star: TOI-5749, TIC 387329912, Gaia DR3 and DR4 2247206157184742528, 2MASS J20394898+6843122, WISE J203949.00+684312.5, TYC 4447-01060-1, TYC 4447-1060-1, APASS 59677601, Gaia DR1 2247206157184742528, Gaia DR2 2247206157184742528, UCAC4 794-031347. Also written: TOI5749, TIC-387329912, TIC387329912.

Names of the planet: TOI-5749.01, TIC 387329912.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | below 0.0001 % | the same |
| without what others wrote | below 0.0001 % | the same |
| with larger errors of the light curve | below 0.0001 % | the same |
| with a heavier star | below 0.0001 % | the same |
| with a lighter star | below 0.0001 % | the same |
| with circular orbits | below 0.0001 % | the same |
| with half the background stars | below 0.0001 % | the same |
| with twice the background stars | below 0.0001 % | the same |
| with larger errors and half the background stars together | below 0.0001 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5749.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 71 transits of which at least half was watched, 69 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 96.3 times, with the measured noise; 165.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 18 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.9 minutes earlier than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 8.0 per cent of searches, from 78 orbits (65 orbits at its phase). Exact interval 0.054247 to 0.11028 after 1200 shifts. At phase 0.5 the dip in the transit-protected TESS SPOC light is 17.8 ± 13.3 ppm (1.34 formal sigma, 1.00 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.21, permutation p 0.85 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2e-05, from 18 sectors. The likeliest other one is 2247206157184784896, 20.0 arcsec away, with 2e-05; it would need an eclipse of 23.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2e-05, from 18 sectors. The likeliest other one is 2247206157184784896, 20.0 arcsec away, with 2e-05; it would need an eclipse of 23.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.047 to 0.11 g/cm3, and this one has 0.07 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 6.9e-07 (6.8e-07 for another source of the dips, 1.5e-08 for a brown dwarf of more than 30 Jupiter masses or a star in front of this one) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 9e-06 that the period is another one. The equation alone says 0. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 1.7e-06 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii or passes the Gaia mass test | holds | 15.32 Earth radii, with its error up to 16.0. A brown dwarf or a small star can be this large. By 33 single speeds of Gaia on a circular orbit with the star's mass at +1 sigma, the 3-sigma upper limit is 18.8 Jupiter masses (limit below 30, NASA Exoplanet Archive), and with the list of the programs's prior and the star's mass error integrated over, the chance of more than 30 is 1.5e-08 (0.0013 for more than 13). No non-contact eccentric 80 Jupiter-mass star (e <= 0.49) hides in these speeds. Its mass may lie between 13 and 30 Jupiter masses: the NASA Exoplanet Archive lists bound companions up to 30 as planets (Christiansen et al. 2025) and the Extrasolar Planets Encyclopaedia originally used a provisional 25 Jupiter-mass ceiling (Schneider et al. 2011) and now lists companions up to 60 Jupiter masses based on the mass-density relation (Hatzes & Rauer 2015), while the IAU working definition places brown dwarfs from 13 on (Lecavelier des Etangs & Lissauer 2022), so published lists call such an object a giant planet (NASA) or a substellar companion / low-mass brown dwarf. | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 198 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- TOI-5749.01 has 15.32 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).
- TOI-5749.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 18.78 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 1.5e-08.
- Period of TOI-5749.01: covered by exam 4 (TESS giants) (1 January 2027). Planets were planted into the real light of 2,000 stars, and nobody knew the truth before the programs were frozen. Of 1643 periods that passed, 1 was wrong (at most 0.34 % at 95 % confidence).
- Another blind test asked whether false planets with the dip of a giant get through. 0 of 568 did, so the true rate is below 0.53 percent at 95 percent confidence. Another 96 of the 664 drawn could not be evaluated, so this holds only for stars that can be evaluated. The test was not built to measure how many real giants pass. It had only 5, and 4 could be evaluated. None of these passed: the rule on the speeds of the star stopped 3 and the rule on the period stopped 1. In rehearsals, 7 of 15 real giants passed before the rules were frozen, and HATS-22 b passed with the frozen rules. A giant that is stopped is not called false. My rules miss many real giants.
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5749_TIC-387329912.json](TOI-5749_TIC-387329912.json): machine-readable summary
- [TOI-5749.01_transit_folded_light.csv](TOI-5749.01_transit_folded_light.csv): the numbers that the folded light in TOI-5749.01_transit.svg is drawn with
- [TOI-5749.01_folded-light.csv](TOI-5749.01_folded-light.csv), [TOI-5749.01_transits.csv](TOI-5749.01_transits.csv): folded light curve and individual transits
- [TOI-5749_TIC-387329912_light-curve-files.csv](TOI-5749_TIC-387329912_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
