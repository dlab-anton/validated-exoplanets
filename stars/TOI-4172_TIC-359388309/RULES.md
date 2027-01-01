# Rules and full measurements: TOI-4172

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4172.01 |
|---|---|
| Period (days) | 4.1915023 ± 0.0000096 |
| Middle of a transit (BJD, TDB) | 2458685.3188 ± 0.0028 |
| Length of the transit (hours) | 3.41 +0.15 −0.10 |
| Depth (parts per million) | 936 ± 40 |
| Radius (Earth radii) | 2.47 +0.20 −0.16 |
| Size of the orbit (AU) | 0.0479 ± 0.0013 |
| Equilibrium temperature, no reflection (K) | 980 ± 20 |
| Transits measured | 199 |
| Public TRICERATOPS alone (FPP) | FPP 2.9 %, NFPP below 0.0001 %; without 38 pixel-excluded neighbours FPP 2.9 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.1 % |
| With all additions (FPP) | 0.59 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4172: 0.775 ± 0.036 solar radii, 0.834 ± 0.070 solar masses, 5050 ± 123 K, 239.91 ± 0.64 parsecs away, TESS magnitude 12.30, right ascension 268.04522, declination 58.36683 degrees (epoch 2000).

Names of this star: TOI-4172, TIC 359388309, Gaia DR3 and DR4 1422721321394307456, 2MASS J17521084+5822005, WISE J175210.85+582200.5, APASS 57400406, Gaia DR2 1422721321394307456, SDSS DR9 1237655748852973773, UCAC4 742-056284. Also written: TOI4172, TIC-359388309, TIC359388309.

Names of the planet: TOI-4172.01, TIC 359388309.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.59 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4172.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 207 transits of which at least half was watched, 199 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 25.1 times, with the measured noise; 34.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 27 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 92.0 per cent of searches, from 229 orbits (199 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9979, all other stars together 0.0021, from 41 sectors. The likeliest other one is 1422721321393148672, 4.0 arcsec away, with 0.0021; it would need an eclipse of 52.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9979, all other stars together 0.0021, from 41 sectors. The likeliest other one is 1422721321393148672, 4.0 arcsec away, with 0.0021; it would need an eclipse of 52.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.081 to 1.1 g/cm3, and this one has 2.5. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00012 that the period is another one. The equation alone says 1.2e-146. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0068 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.47 Earth radii, with its error up to 2.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.96, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, GitHub, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 65 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4172.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4172_TIC-359388309.json](TOI-4172_TIC-359388309.json): machine-readable summary
- [TOI-4172.01_transit_folded_light.csv](TOI-4172.01_transit_folded_light.csv): the numbers that the folded light in TOI-4172.01_transit.svg is drawn with
- [TOI-4172.01_folded-light.csv](TOI-4172.01_folded-light.csv), [TOI-4172.01_transits.csv](TOI-4172.01_transits.csv): folded light curve and individual transits
- [TOI-4172_TIC-359388309_light-curve-files.csv](TOI-4172_TIC-359388309_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
