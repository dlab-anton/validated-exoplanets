# Rules and full measurements: TOI-7727

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7727.01 |
|---|---|
| Period (days) | 2.5766396 ± 0.0000056 |
| Middle of a transit (BJD, TDB) | 2458546.2894 ± 0.0043 |
| Length of the transit (hours) | 2.175 ± 0.088 |
| Depth (parts per million) | 1236 ± 89 |
| Radius (Earth radii) | 2.84 ± 0.16 |
| Size of the orbit (AU) | 0.03416 ± 0.00094 |
| Equilibrium temperature, no reflection (K) | 1155 ± 24 |
| Transits measured | 40 |
| Public TRICERATOPS alone (FPP) | FPP 0.97 %, NFPP below 0.0001 %; without 29 pixel-excluded neighbours FPP 0.97 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.34 % |
| With all additions (FPP) | 0.19 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7727: 0.801 ± 0.038 solar radii, 0.810 ± 0.069 solar masses, 4944 ± 119 K, 222.20 ± 0.60 parsecs away, TESS magnitude 12.14, right ascension 159.17567, declination -13.12920 degrees (epoch 2000).

Names of this star: TOI-7727, TIC 386563408, Gaia DR3 and DR4 3751318380146798080, 2MASS J10364216-1307450, WISE J103642.18-130745.4, APASS 6057398, Gaia DR2 3751318380146798080, UCAC4 385-057397. Also written: TOI7727, TIC-386563408, TIC386563408.

Names of the planet: TOI-7727.01, TIC 386563408.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.19 % | the same |
| without what others wrote | 0.19 % | the same |
| with larger errors of the light curve | 0.19 % | the same |
| with a heavier star | 0.24 % | the same |
| with a lighter star | 0.11 % | the same |
| with circular orbits | 0.16 % | the same |
| with half the background stars | 0.18 % | the same |
| with twice the background stars | 0.19 % | the same |
| with heavier star and larger errors together | 0.25 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7727.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 40 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.9 times, with the measured noise; 19.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 88.7 per cent of searches, from 45 orbits (38 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.02, permutation p 0.41 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.1e-18, from 3 sectors. The likeliest other one is 3751318685089379328, 68.4 arcsec away, with 1.1e-18; it would need an eclipse of 119 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.1e-18, from 3 sectors. The likeliest other one is 3751318685089379328, 68.4 arcsec away, with 1.1e-18; it would need an eclipse of 119 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.21 to 2.7 g/cm3, and this one has 2.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0019 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00045 that the period is another one. The equation alone says 2.4e-42. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.002 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.84 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 62 times in a row. It is left alone for 7 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7727.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7727_TIC-386563408.json](TOI-7727_TIC-386563408.json): machine-readable summary
- [TOI-7727.01_transit_folded_light.csv](TOI-7727.01_transit_folded_light.csv): the numbers that the folded light in TOI-7727.01_transit.svg is drawn with
- [TOI-7727.01_folded-light.csv](TOI-7727.01_folded-light.csv), [TOI-7727.01_transits.csv](TOI-7727.01_transits.csv): folded light curve and individual transits
- [TOI-7727_TIC-386563408_light-curve-files.csv](TOI-7727_TIC-386563408_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
