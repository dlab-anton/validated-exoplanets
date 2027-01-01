# Rules and full measurements: TIC 29778632

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 29778632.91 | TIC 29778632.93 |
|---|---|---|
| Period (days) | 25.629433 ± 0.000086 | 9.699441 +0.000035 −0.000043 |
| Middle of a transit (BJD, TDB) | 2458326.2039 ± 0.0044 | 2458329.1271 ± 0.0052 |
| Length of the transit (hours) | 7.32 ± 0.17 | 5.15 ± 0.15 |
| Depth (parts per million) | 1044 ± 42 | 394 ± 31 |
| Radius (Earth radii) | 4.36 +0.17 −0.15 | 2.72 ± 0.14 |
| Size of the orbit (AU) | 0.1709 ± 0.0036 | 0.0897 ± 0.0019 |
| Equilibrium temperature, no reflection (K) | 779 ± 13 | 1075 ± 18 |
| Transits measured | 36 | 79 |
| Public TRICERATOPS alone (FPP) | FPP 0.61 %, NFPP below 0.0001 %; without 62 pixel-excluded neighbours FPP 0.61 %, NFPP below 0.0001 % | FPP 0.37 %, NFPP below 0.0001 %; without 62 pixel-excluded neighbours FPP 0.37 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.29 % | 0.16 % |
| With all additions (FPP) | 0.18 % | 0.097 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TIC 29778632: 1.331 ± 0.062 solar radii, 1.032 ± 0.071 solar masses, 5790 ± 129 K, 402.5 ± 1.7 parsecs away, TESS magnitude 11.69, right ascension 64.82168, declination -67.30032 degrees (epoch 2000.0).

Names of this star: TIC 29778632, Gaia DR3 and DR4 4668621621028782976, 2MASS J04191719-6718011, WISE J041917.24-671801.1, APASS 32424953, Gaia DR2 4668621621028782976, UCAC4 114-003691. Also written: TIC-29778632, TIC29778632.

Names of the planets: TIC 29778632.91; TIC 29778632.93.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.28 % | the same |
| without what others wrote | 0.18 % | the same |
| with larger errors of the light curve | 0.23 % | the same |
| with a heavier star | 0.25 % | the same |
| with a lighter star | 0.015 % | the same |
| with circular orbits | below 0.0001 % | the same |
| with half the background stars | 0.27 % | the same |
| with twice the background stars | 0.29 % | the same |
| without any one of the 24 rules | | the same |

**Signal 93: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.105 % | the same |
| without what others wrote | 0.097 % | the same |
| with larger errors of the light curve | 0.11 % | the same |
| with a heavier star | 0.14 % | the same |
| with a lighter star | 0.066 % | the same |
| with circular orbits | 0.0002 % | the same |
| with half the background stars | 0.104 % | the same |
| with twice the background stars | 0.104 % | the same |
| with heavier star and larger errors together | 0.16 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 29778632.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 38 transits of which at least half was watched, 36 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 27.1 times, with the measured noise; 38.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 30 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | does not hold | the even ones come 22.0 minutes earlier than halfway between the odd ones, 3.4 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 4.2 per cent of searches, from 48 orbits (28 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is -9.2 ± 33.4 ppm (-0.28 formal sigma, -1.00 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.31, permutation p 0.94 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.6e-121, from 28 sectors. The likeliest other one is 4668621380510613248, 137.4 arcsec away, with 2.5e-121; it would need an eclipse of 47.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.6e-121, from 28 sectors. The likeliest other one is 4668621380510613248, 137.4 arcsec away, with 2.5e-121; it would need an eclipse of 47.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.034 to 0.62 g/cm3, and this one has 0.61 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 9.7e-05 that the period is another one. The equation alone says 7.3e-116. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0025 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.36 Earth radii, with its error up to 4.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TIC 29778632.93: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 88 transits of which at least half was watched, 79 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.6 times, with the measured noise; 18.2 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 10 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes later than halfway between the odd ones, 0.5 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 99.8 per cent of searches, from 116 orbits (78 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is -8.0 ± 24.4 ppm (-0.33 formal sigma, -2.17 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.00, permutation p 0.42 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.6e-05, from 34 sectors. The likeliest other one is 4668621621028857344, 17.8 arcsec away, with 1.5e-05; it would need an eclipse of 60.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.6e-05, from 34 sectors. The likeliest other one is 4668621621028857344, 17.8 arcsec away, with 1.5e-05; it would need an eclipse of 60.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.043 to 0.7 g/cm3, and this one has 0.61 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00097 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00051 that the period is another one. The equation alone says 3.1e-35. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.72 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 29778632.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 29778632.93: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-29778632.json](TIC-29778632.json): machine-readable summary
- [TIC-29778632.91_transit_folded_light.csv](TIC-29778632.91_transit_folded_light.csv): the numbers that the folded light in TIC-29778632.91_transit.svg is drawn with
- [TIC-29778632.93_transit_folded_light.csv](TIC-29778632.93_transit_folded_light.csv): the numbers that the folded light in TIC-29778632.93_transit.svg is drawn with
- [TIC-29778632.91_folded-light.csv](TIC-29778632.91_folded-light.csv), [TIC-29778632.91_transits.csv](TIC-29778632.91_transits.csv): folded light curve and individual transits
- [TIC-29778632.93_folded-light.csv](TIC-29778632.93_folded-light.csv), [TIC-29778632.93_transits.csv](TIC-29778632.93_transits.csv): folded light curve and individual transits
- [TIC-29778632_light-curve-files.csv](TIC-29778632_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
