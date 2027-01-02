# Rules and full measurements: TOI-5912

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5912.01 |
|---|---|
| Period (days) | 6.904299 ± 0.000037 |
| Middle of a transit (BJD, TDB) | 2459799.4918 ± 0.0024 |
| Length of the transit (hours) | 6.14 ± 0.14 |
| Depth (parts per million) | 4305 ± 145 |
| Radius (Earth radii) | 15.68 ± 0.91 |
| Size of the orbit (AU) | 0.0765 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 1473 ± 28 |
| Transits measured | 11 |
| Public TRICERATOPS alone (FPP) | FPP 9.9 %, NFPP 0.013 %; without 99 pixel-excluded neighbours FPP 9.9 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 6.9 % |
| With all additions (FPP) | 0.44 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5912: 2.26 ± 0.11 solar radii, 1.271 ± 0.095 solar masses, 5618 ± 134 K, 773.2 ± 7.2 parsecs away, TESS magnitude 12.15, right ascension 326.60438, declination 25.11302 degrees (epoch 2000.0).

Names of this star: TOI-5912, TIC 16538820, Gaia DR3 and DR4 1799225400171344512, 2MASS J21462505+2506468, WISE J214625.05+250646.9, APASS 46566218, Gaia DR2 1799225400171344512, SDSS DR9 1237680444906864757, UCAC4 576-125221. Also written: TOI5912, TIC-16538820, TIC16538820.

Names of the planet: TOI-5912.01, TIC 16538820.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.44 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5912.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 12 transits of which at least half was watched, 11 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 33.3 times, with the measured noise; 51.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.9 minutes later than halfway between the odd ones, 1.2 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 84.5 per cent of searches, from 12 orbits (11 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is 67.1 ± 98.2 ppm (0.68 formal sigma, 1.98 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.06, permutation p 0.58 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3.5e-06, from 2 sectors. The likeliest other one is 1799226877640155136, 33.6 arcsec away, with 3.5e-06; it would need an eclipse of 62.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3.5e-06, from 2 sectors. The likeliest other one is 1799226877640155136, 33.6 arcsec away, with 3.5e-06; it would need an eclipse of 62.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.036 to 0.31 g/cm3, and this one has 0.15 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0044 (0.0044 for another source of the dips, 8.9e-07 for a brown dwarf of more than 30 Jupiter masses or a star in front of this one) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 6.2e-05 that the period is another one. The equation alone says 1.5e-47. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0055 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii or passes the Gaia mass test | holds | 15.68 Earth radii, with its error up to 16.6. A brown dwarf or a small star can be this large. By 27 single speeds of Gaia on a circular orbit with the star's mass at +1 sigma, the 3-sigma upper limit is 29.0 Jupiter masses (limit below 30, NASA Exoplanet Archive), and with the list of the programs's prior and the star's mass error integrated over, the chance of more than 30 is 8.9e-07 (0.00084 for more than 13). No non-contact eccentric 80 Jupiter-mass star (e <= 0.56) hides in these speeds. Its mass may lie between 13 and 30 Jupiter masses: the NASA Exoplanet Archive lists bound companions up to 30 as planets (Christiansen et al. 2025) and the Extrasolar Planets Encyclopaedia originally used a provisional 25 Jupiter-mass ceiling (Schneider et al. 2011) and now lists companions up to 60 Jupiter masses based on the mass-density relation (Hatzes & Rauer 2015), while the IAU working definition places brown dwarfs from 13 on (Lecavelier des Etangs & Lissauer 2022), so published lists call such an object a giant planet (NASA) or a substellar companion / low-mass brown dwarf. | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 26 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- TOI-5912.01 has 15.68 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).
- TOI-5912.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 29.01 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 8.93e-07.
- Period of TOI-5912.01: covered by exam 4 (TESS giants) (1 January 2027). Planets were planted into the real light of 2,000 stars, and nobody knew the truth before the programs were frozen. Of 1643 periods that passed, 1 was wrong (at most 0.34 % at 95 % confidence).
- Another blind test asked whether false planets with the dip of a giant get through. 0 of 568 did, so the true rate is below 0.53 percent at 95 percent confidence. Another 96 of the 664 drawn could not be evaluated, so this holds only for stars that can be evaluated. The test was not built to measure how many real giants pass. It had only 5, and 4 could be evaluated. None of these passed: the rule on the speeds of the star stopped 3 and the rule on the period stopped 1. In rehearsals, 7 of 15 real giants passed before the rules were frozen, and HATS-22 b passed with the frozen rules. A giant that is stopped is not called false. My rules miss many real giants.
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5912_TIC-16538820.json](TOI-5912_TIC-16538820.json): machine-readable summary
- [TOI-5912.01_transit_folded_light.csv](TOI-5912.01_transit_folded_light.csv): the numbers that the folded light in TOI-5912.01_transit.svg is drawn with
- [TOI-5912.01_folded-light.csv](TOI-5912.01_folded-light.csv), [TOI-5912.01_transits.csv](TOI-5912.01_transits.csv): folded light curve and individual transits
- [TOI-5912_TIC-16538820_light-curve-files.csv](TOI-5912_TIC-16538820_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
