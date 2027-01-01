# Rules and full measurements: TOI-4107

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4107.01 |
|---|---|
| Period (days) | 3.5323094 ± 0.0000043 |
| Middle of a transit (BJD, TDB) | 2458685.5464 ± 0.0017 |
| Length of the transit (hours) | 1.996 ± 0.040 |
| Depth (parts per million) | 2350 ± 81 |
| Radius (Earth radii) | 3.01 ± 0.17 |
| Size of the orbit (AU) | 0.03859 ± 0.00064 |
| Equilibrium temperature, no reflection (K) | 777 ± 12 |
| Transits measured | 245 |
| Public TRICERATOPS alone (FPP) | FPP 7.3 %, NFPP 6.2 %; without 53 pixel-excluded neighbours FPP 1.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.35 % |
| With all additions (FPP) | 0.19 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4107: 0.630 ± 0.028 solar radii, 0.612 ± 0.031 solar masses, 3987 ± 96 K, 152.57 ± 0.27 parsecs away, TESS magnitude 12.84, right ascension 269.24083, declination 58.88260 degrees (epoch 2000).

Names of this star: TOI-4107, TIC 232632239, Gaia DR3 and DR4 1422770627618803328, 2MASS J17565779+5852574, WISE J175657.77+585257.4, APASS 57823711, Gaia DR2 1422770627618803328, UCAC4 745-053310. Also written: TOI4107, TIC-232632239, TIC232632239.

Names of the planet: TOI-4107.01, TIC 232632239.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 25 % | **candidate** |
| without what others wrote | 0.19 % | the same |
| with larger errors of the light curve | 0.16 % | the same |
| with a heavier star | 0.15 % | the same |
| with a lighter star | 0.18 % | the same |
| with circular orbits | 0.24 % | the same |
| with half the background stars | 0.17 % | the same |
| with twice the background stars | 0.18 % | the same |
| with circular orbits and lighter star together | 0.24 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4107.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 255 transits of which at least half was watched, 245 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 32.6 times, with the measured noise; 44.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 37 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.8 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 1.1 per cent of searches, from 295 orbits (229 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.23, permutation p 0.069 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9995, all other stars together 0.00049, from 28 sectors. The likeliest other one is 1422770627618803200, 10.1 arcsec away, with 0.00024; it would need an eclipse of 2.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9995, all other stars together 0.00049, from 28 sectors. The likeliest other one is 1422770627618803200, 10.1 arcsec away, with 0.00024; it would need an eclipse of 2.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.49 to 4.6 g/cm3, and this one has 3.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0019 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 9.4e-05 that the period is another one. The equation alone says 6.1e-238. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.01 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98. El-Badry et al. (2021) list another star, 12 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.993613 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 67 times in a row. It is left alone for 15 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4107.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4107_TIC-232632239.json](TOI-4107_TIC-232632239.json): machine-readable summary
- [TOI-4107.01_transit_folded_light.csv](TOI-4107.01_transit_folded_light.csv): the numbers that the folded light in TOI-4107.01_transit.svg is drawn with
- [TOI-4107.01_folded-light.csv](TOI-4107.01_folded-light.csv), [TOI-4107.01_transits.csv](TOI-4107.01_transits.csv): folded light curve and individual transits
- [TOI-4107_TIC-232632239_light-curve-files.csv](TOI-4107_TIC-232632239_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
