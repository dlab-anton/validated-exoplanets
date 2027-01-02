# Rules and full measurements: TIC 13202532

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 13202532.01 |
|---|---|
| Period (days) | 5.5411810 ± 0.0000051 |
| Middle of a transit (BJD, TDB) | 2458440.2592 ± 0.0016 |
| Length of the transit (hours) | 8.242 ± 0.089 |
| Depth (parts per million) | 2605 ± 50 |
| Radius (Earth radii) | 16.22 ± 0.89 |
| Size of the orbit (AU) | 0.0680 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 1763 ± 32 |
| Transits measured | 12 |
| Public TRICERATOPS alone (FPP) | FPP 1.9 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.3 % |
| With all additions (FPP) | 0.0021 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TIC 13202532: 3.05 ± 0.14 solar radii, 1.38 ± 0.10 solar masses, 5461 ± 126 K, 581.1 ± 3.8 parsecs away, TESS magnitude 10.87, right ascension 77.26887, declination -29.46178 degrees (epoch 2000.0).

Names of this star: TIC 13202532, Gaia DR3 and DR4 4876164233297216512, 2MASS J05090453-2927424, WISE J050904.53-292742.4, TYC 6485-01139-1, TYC 6485-1139-1, APASS 13921203, Gaia DR2 4876164233297216512, UCAC4 303-006575. Also written: TIC-13202532, TIC13202532.

Names of the planet: TIC 13202532.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.0021 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 13202532.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 14 transits of which at least half was watched, 12 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 58.9 times, with the measured noise; 88.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.1 minutes earlier than halfway between the odd ones, 0.0 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 40.1 per cent of searches, from 15 orbits (13 orbits at its phase). Half orbit not measured: no SPOC light | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.15, permutation p 0.15 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | no pixel file of a sector with a transit. The odds count every non-arithmetic neighbour without pixel weights, and give them 9.7e-49 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | not measured. That is told and does not decide: the odds count every neighbour | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.032 to 0.1 g/cm3, and this one has 0.069 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 2.1e-05 (2.1e-05 for another source of the dips, 1.4e-22 for a brown dwarf of more than 30 Jupiter masses or a star in front of this one) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 2e-05 that the period is another one. The equation alone says 1.2e-34. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 3.9e-05 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 9.7e-49 with the neighbours' light counted right (the larger of the two; 5.1e-51 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii or passes the Gaia mass test | holds | 16.22 Earth radii, with its error up to 17.1. A brown dwarf or a small star can be this large. By 46 single speeds of Gaia on a circular orbit with the star's mass at +1 sigma, the 3-sigma upper limit is 7.9 Jupiter masses (limit below 30, NASA Exoplanet Archive), and with the list of the programs's prior and the star's mass error integrated over, the chance of more than 30 is 1.4e-22 (8e-09 for more than 13). No non-contact eccentric 80 Jupiter-mass star (e <= 0.49) hides in these speeds. | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2 January 2027. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 21 times in a row. It is left alone for 6 more minutes | a duty of whoever publishes |

## How the programs were tested

- TIC 13202532.01 has 16.22 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).
- TIC 13202532.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, and below the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 7.93 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 1.38e-22.
- Period of TIC 13202532.01: covered by exam 4 (TESS giants) (1 January 2027). Planets were planted into the real light of 2,000 stars, and nobody knew the truth before the programs were frozen. Of 1643 periods that passed, 1 was wrong (at most 0.34 % at 95 % confidence).
- Another blind test asked whether false planets with the dip of a giant get through. 0 of 568 did, so the true rate is below 0.53 percent at 95 percent confidence. Another 96 of the 664 drawn could not be evaluated, so this holds only for stars that can be evaluated. The test was not built to measure how many real giants pass. It had only 5, and 4 could be evaluated. None of these passed: the rule on the speeds of the star stopped 3 and the rule on the period stopped 1. In rehearsals, 7 of 15 real giants passed before the rules were frozen, and HATS-22 b passed with the frozen rules. A giant that is stopped is not called false. My rules miss many real giants.
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-13202532.json](TIC-13202532.json): machine-readable summary
- [TIC-13202532.01_transit_folded_light.csv](TIC-13202532.01_transit_folded_light.csv): the numbers that the folded light in TIC-13202532.01_transit.svg is drawn with
- [TIC-13202532.01_folded-light.csv](TIC-13202532.01_folded-light.csv), [TIC-13202532.01_transits.csv](TIC-13202532.01_transits.csv): folded light curve and individual transits
- [TIC-13202532_light-curve-files.csv](TIC-13202532_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
