# Rules and full measurements: TOI-3891

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-3891.01 |
|---|---|
| Period (days) | 2.769391 ± 0.000019 |
| Middle of a transit (BJD, TDB) | 2458712.3104 ± 0.0080 |
| Length of the transit (hours) | 3.27 +0.65 −0.35 |
| Depth (parts per million) | 849 ± 104 |
| Radius (Earth radii) | 2.85 +0.86 −0.30 |
| Size of the orbit (AU) | 0.03797 ± 0.00086 |
| Equilibrium temperature, no reflection (K) | 1252 ± 21 |
| Transits measured | 49 |
| Public TRICERATOPS alone (FPP) | FPP 2.5 %, NFPP 0.43 %; without 22 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.89 % |
| With all additions (FPP) | 0.52 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-3891: 0.912 ± 0.041 solar radii, 0.953 ± 0.066 solar masses, 5298 ± 114 K, 327.4 ± 1.2 parsecs away, TESS magnitude 12.39, right ascension 197.14536, declination 55.05135 degrees (epoch 2000).

Names of this star: TOI-3891, TIC 459215281, Gaia DR3 and DR4 1564343676091924608, 2MASS J13083489+5503049, WISE J130834.85+550304.9, APASS 56914160, Gaia DR2 1564343676091924608, SDSS DR9 1237658918532939867, UCAC4 726-048666. Also written: TOI3891, TIC-459215281, TIC459215281.

Names of the planet: TOI-3891.01, TIC 459215281.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.52 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-3891.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 50 transits of which at least half was watched, 49 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.2 times, with the measured noise; 13.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 16.0 minutes later than halfway between the odd ones, 1.6 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 47.5 per cent of searches, from 51 orbits (47 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is -66.3 ± 71.3 ppm (-0.93 formal sigma, -9.61 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.16, permutation p 0.8 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.6e-05, from 7 sectors. The likeliest other one is 1564343671796485760, 35.3 arcsec away, with 2.6e-05; it would need an eclipse of 40.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.6e-05, from 7 sectors. The likeliest other one is 1564343671796485760, 35.3 arcsec away, with 2.6e-05; it would need an eclipse of 40.7 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.017 to 1.2 g/cm3, and this one has 1.8. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0052 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0012 that the period is another one. The equation alone says 2.3e-13. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0053 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.85 Earth radii, with its error up to 3.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but the auto-fpp catalogue doubts it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 65 times in a row. It is left alone for 12 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-3891.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-3891_TIC-459215281.json](TOI-3891_TIC-459215281.json): machine-readable summary
- [TOI-3891.01_transit_folded_light.csv](TOI-3891.01_transit_folded_light.csv): the numbers that the folded light in TOI-3891.01_transit.svg is drawn with
- [TOI-3891.01_folded-light.csv](TOI-3891.01_folded-light.csv), [TOI-3891.01_transits.csv](TOI-3891.01_transits.csv): folded light curve and individual transits
- [TOI-3891_TIC-459215281_light-curve-files.csv](TOI-3891_TIC-459215281_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
