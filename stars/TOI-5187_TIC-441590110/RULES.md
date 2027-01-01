# Rules and full measurements: TOI-5187

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5187.91 |
|---|---|
| Period (days) | 6.462501 ± 0.000035 |
| Middle of a transit (BJD, TDB) | 2458821.8928 ± 0.0054 |
| Length of the transit (hours) | 2.95 ± 0.11 |
| Depth (parts per million) | 859 ± 77 |
| Radius (Earth radii) | 4.15 ± 0.30 |
| Size of the orbit (AU) | 0.0728 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 1283 ± 23 |
| Transits measured | 27 |
| Public TRICERATOPS alone (FPP) | FPP 2.3 %, NFPP below 0.0001 %; without 31 pixel-excluded neighbours FPP 2.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.2 % |
| With all additions (FPP) | 0.59 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5187: 1.321 ± 0.060 solar radii, 1.227 ± 0.099 solar masses, 6250 ± 140 K, 439.0 ± 2.0 parsecs away, TESS magnitude 11.62, right ascension 113.27304, declination 77.57775 degrees (epoch 2000).

Names of this star: TOI-5187, TIC 441590110, Gaia DR3 and DR4 1137101147191379840, 2MASS J07330551+7734399, WISE J073305.50+773439.7, TYC 4531-01966-1, TYC 4531-1966-1, APASS 60866741, Gaia DR2 1137101147191379840, UCAC4 838-009604. Also written: TOI5187, TIC-441590110, TIC441590110.

Names of the planet: TOI-5187.91, TIC 441590110.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.59 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5187.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 27 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 12.2 times, with the measured noise; 17.9 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.2 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 69.0 per cent of searches, from 35 orbits (31 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is -49.6 ± 54.1 ppm (-0.92 formal sigma, -6.11 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.05, permutation p 0.52 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 6.9e-41, from 9 sectors. The likeliest other one is 1137104587461293952, 207.8 arcsec away, with 2.3e-41; it would need an eclipse of 2.74 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 6.9e-41, from 9 sectors. The likeliest other one is 1137104587461293952, 207.8 arcsec away, with 2.3e-41; it would need an eclipse of 2.74 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.2 to 3 g/cm3, and this one has 0.75 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00051 that the period is another one. The equation alone says 9.7e-09. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0062 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.15 Earth radii, with its error up to 4.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 64 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5187.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5187_TIC-441590110.json](TOI-5187_TIC-441590110.json): machine-readable summary
- [TOI-5187.91_transit_folded_light.csv](TOI-5187.91_transit_folded_light.csv): the numbers that the folded light in TOI-5187.91_transit.svg is drawn with
- [TOI-5187.91_folded-light.csv](TOI-5187.91_folded-light.csv), [TOI-5187.91_transits.csv](TOI-5187.91_transits.csv): folded light curve and individual transits
- [TOI-5187_TIC-441590110_light-curve-files.csv](TOI-5187_TIC-441590110_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/b70e365ddd63/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-01: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
