# Rules and full measurements: TOI-4301

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4301.01 |
|---|---|
| Period (days) | 6.544617 ± 0.000011 |
| Middle of a transit (BJD, TDB) | 2458575.7600 +0.0028 −0.0023 |
| Length of the transit (hours) | 2.296 +0.065 −0.054 |
| Depth (parts per million) | 588 ± 39 |
| Radius (Earth radii) | 2.49 ± 0.16 |
| Size of the orbit (AU) | 0.0693 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 1030 ± 21 |
| Transits measured | 24 |
| Public TRICERATOPS alone (FPP) | FPP 2.2 %, NFPP 0.0023 %; without 220 pixel-excluded neighbours FPP 2.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.67 % |
| With all additions (FPP) | 0.33 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4301: 0.962 ± 0.045 solar radii, 1.029 ± 0.088 solar masses, 5735 ± 153 K, 143.15 ± 0.23 parsecs away, TESS magnitude 10.17, right ascension 166.25137, declination -46.03462 degrees (epoch 2000).

Names of this star: TOI-4301, TIC 307079330, Gaia DR3 and DR4 5386577390843850752, 2MASS J11050032-4602045, WISE J110500.26-460204.4, TYC 8200-02019-1, TYC 8200-2019-1, APASS 22987032, Gaia DR2 5386577390843850752, UCAC4 220-054930. Also written: TOI4301, TIC-307079330, TIC307079330.

Names of the planet: TOI-4301.01, TIC 307079330.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.33 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4301.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 24 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 16.0 times, with the measured noise; 20.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 14.3 per cent of searches, from 28 orbits (20 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.27, permutation p 0.92 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00025, from 7 sectors. The likeliest other one is 5386577390843851008, 14.6 arcsec away, with 9.3e-05; it would need an eclipse of 0.834 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00025, from 7 sectors. The likeliest other one is 5386577390843851008, 14.6 arcsec away, with 9.3e-05; it would need an eclipse of 0.834 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.38 to 5.7 g/cm3, and this one has 1.6 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0033 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00036 that the period is another one. The equation alone says 1e-44. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0035 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.49 Earth radii, with its error up to 2.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00. El-Badry et al. (2021) list another star, 35 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4301.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4301_TIC-307079330.json](TOI-4301_TIC-307079330.json): machine-readable summary
- [TOI-4301.01_transit_folded_light.csv](TOI-4301.01_transit_folded_light.csv): the numbers that the folded light in TOI-4301.01_transit.svg is drawn with
- [TOI-4301.01_folded-light.csv](TOI-4301.01_folded-light.csv), [TOI-4301.01_transits.csv](TOI-4301.01_transits.csv): folded light curve and individual transits
- [TOI-4301_TIC-307079330_light-curve-files.csv](TOI-4301_TIC-307079330_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
