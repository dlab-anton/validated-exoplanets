# Rules and full measurements: TOI-7715

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7715.02 |
|---|---|
| Period (days) | 6.88974 ± 0.00051 |
| Middle of a transit (BJD, TDB) | 2460995.4947 ± 0.0021 |
| Length of the transit (hours) | 2.586 ± 0.057 |
| Depth (parts per million) | 2249 ± 149 |
| Radius (Earth radii) | 3.03 +0.18 −0.14 |
| Size of the orbit (AU) | 0.0605 ± 0.0010 |
| Equilibrium temperature, no reflection (K) | 635.6 ± 9.3 |
| Transits measured | 4 |
| Public TRICERATOPS alone (FPP) | FPP 0.5 %, NFPP below 0.0001 %; without 106 pixel-excluded neighbours FPP 0.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.5 % |
| With all additions (FPP) | 0.46 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7715: 0.642 ± 0.027 solar radii, 0.621 ± 0.031 solar masses, 4048 ± 97 K, 56.891 ± 0.043 parsecs away, TESS magnitude 10.64, right ascension 86.14034, declination 5.30036 degrees (epoch 2000).

Names of this star: TOI-7715, TIC 200001699, Gaia DR3 and DR4 3320743712539502592, 2MASS J05443367+0518012, WISE J054433.63+051800.4, TYC 0123-00431-1, TYC 123-431-1, APASS 38141249, Gaia DR2 3320743712539502592, UCAC4 477-012909. Also written: TOI7715, TIC-200001699, TIC200001699.

Names of the planet: TOI-7715.02, TIC 200001699.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.47 % | the same |
| without what others wrote | 0.46 % | the same |
| with larger errors of the light curve | 0.51 % | the same |
| with a heavier star | 0.53 % | the same |
| with a lighter star | 0.45 % | the same |
| with circular orbits | 0.21 % | the same |
| with half the background stars | 0.47 % | the same |
| with twice the background stars | 0.47 % | the same |
| with heavier star and larger errors together | 0.57 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7715.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits of which at least half was watched, 4 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 14.7 times, with the measured noise; 29.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 5.5 minutes earlier than halfway between the odd ones, 1.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 46.7 per cent of searches, from 4 orbits (5 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.01, permutation p 0.44 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.7e-05, from 1 sectors. The likeliest other one is 3320744468454093824, 35.0 arcsec away, with 9.8e-06; it would need an eclipse of 76.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.7e-05, from 1 sectors. The likeliest other one is 3320744468454093824, 35.0 arcsec away, with 9.8e-06; it would need an eclipse of 76.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.76 to 4.2 g/cm3, and this one has 3.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0046 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00051 that the period is another one. The equation alone says 1.4e-14. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.005 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.03 Earth radii, with its error up to 3.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04 in Gaia DR4, the newest and longest data, which decides. The older DR3 gave 1.49, above the limit of 1.4. There is no other sign in the measurements available | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but the deposits on Zenodo about TESS doubts it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 59 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7715.02: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7715_TIC-200001699.json](TOI-7715_TIC-200001699.json): machine-readable summary
- [TOI-7715.02_transit_folded_light.csv](TOI-7715.02_transit_folded_light.csv): the numbers that the folded light in TOI-7715.02_transit.svg is drawn with
- [TOI-7715.02_folded-light.csv](TOI-7715.02_folded-light.csv), [TOI-7715.02_transits.csv](TOI-7715.02_transits.csv): folded light curve and individual transits
- [TOI-7715_TIC-200001699_light-curve-files.csv](TOI-7715_TIC-200001699_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: gave data.json back the pixel files that it had lost; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
