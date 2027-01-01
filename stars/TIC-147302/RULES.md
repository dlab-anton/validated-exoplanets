# Rules and full measurements: TIC 147302

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 147302.91 |
|---|---|
| Period (days) | 8.534486 ± 0.000090 |
| Middle of a transit (BJD, TDB) | 2458606.9110 ± 0.0097 |
| Length of the transit (hours) | 3.59 ± 0.19 |
| Depth (parts per million) | 1617 ± 161 |
| Radius (Earth radii) | 3.99 ± 0.27 |
| Size of the orbit (AU) | 0.0819 ± 0.0022 |
| Equilibrium temperature, no reflection (K) | 942 ± 20 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 5 %, NFPP 3.1 %; without 100 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.89 % |
| With all additions (FPP) | 0.51 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TIC 147302: 0.983 ± 0.047 solar radii, 1.008 ± 0.085 solar masses, 5638 ± 153 K, 211.49 ± 0.54 parsecs away, TESS magnitude 11.21, right ascension 223.36964, declination -24.32719 degrees (epoch 2000.0).

Names of this star: TIC 147302, Gaia DR3 and DR4 6229485987060268032, 2MASS J14532871-2419377, WISE J145328.73-241938.3, APASS 11339921, Gaia DR2 6229485987060268032, UCAC4 329-072158. Also written: TIC-147302, TIC147302.

Names of the planet: TIC 147302.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 83 % | **candidate** |
| without what others wrote | 0.51 % | the same |
| with larger errors of the light curve | 0.52 % | the same |
| with a heavier star | 0.64 % | the same |
| with a lighter star | 0.48 % | the same |
| with circular orbits | 0.23 % | the same |
| with half the background stars | 0.46 % | the same |
| with twice the background stars | 0.58 % | the same |
| with heavier star and twice the background stars together | 0.73 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 147302.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.9 times, with the measured noise; 17.8 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 97.3 per cent of searches, from 8 orbits (6 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.17, permutation p 0.79 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9994, all other stars together 0.00057, from 2 sectors. The likeliest other one is 6229485682119362176, 26.4 arcsec away, with 0.00032; it would need an eclipse of 39.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9994, all other stars together 0.00057, from 2 sectors. The likeliest other one is 6229485682119362176, 26.4 arcsec away, with 0.00032; it would need an eclipse of 39.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.035 to 2.2 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0051 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00061 that the period is another one. The equation alone says 6.9e-06. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0053 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.99 Earth radii, with its error up to 4.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 15 times in a row. It is left alone for 13 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 147302.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-147302.json](TIC-147302.json): machine-readable summary
- [TIC-147302.91_transit_folded_light.csv](TIC-147302.91_transit_folded_light.csv): the numbers that the folded light in TIC-147302.91_transit.svg is drawn with
- [TIC-147302.91_folded-light.csv](TIC-147302.91_folded-light.csv), [TIC-147302.91_transits.csv](TIC-147302.91_transits.csv): folded light curve and individual transits
- [TIC-147302_light-curve-files.csv](TIC-147302_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
