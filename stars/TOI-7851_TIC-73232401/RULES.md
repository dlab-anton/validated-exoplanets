# Rules and full measurements: TOI-7851

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7851.01 |
|---|---|
| Period (days) | 11.0074349 ± 0.0000096 |
| Middle of a transit (BJD, TDB) | 2458582.2020 ± 0.0014 |
| Length of the transit (hours) | 3.651 ± 0.052 |
| Depth (parts per million) | 1613 ± 54 |
| Radius (Earth radii) | 3.75 +0.20 −0.15 |
| Size of the orbit (AU) | 0.0974 ± 0.0024 |
| Equilibrium temperature, no reflection (K) | 844 ± 16 |
| Transits measured | 8 |
| Public TRICERATOPS alone (FPP) | FPP 1.7 %, NFPP below 0.0001 %; without 147 pixel-excluded neighbours FPP 1.7 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.47 % |
| With all additions (FPP) | 0.25 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7851: 0.924 ± 0.044 solar radii, 1.009 ± 0.088 solar masses, 5684 ± 144 K, 132.20 ± 0.22 parsecs away, TESS magnitude 10.24, right ascension 190.24401, declination -43.18980 degrees (epoch 2000).

Names of this star: TOI-7851, TIC 73232401, Gaia DR3 and DR4 6133767280751815808, 2MASS J12405855-4311232, WISE J124058.51-431123.7, TYC 7783-00258-1, TYC 7783-258-1, APASS 20695913, Gaia DR2 6133767280751815808, UCAC4 235-061548. Also written: TOI7851, TIC-73232401, TIC73232401.

Names of the planet: TOI-7851.01, TIC 73232401.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.21 % | the same |
| without what others wrote | 0.25 % | the same |
| with larger errors of the light curve | 0.21 % | the same |
| with a heavier star | 0.27 % | the same |
| with a lighter star | 0.18 % | the same |
| with circular orbits | 0.15 % | the same |
| with half the background stars | 0.21 % | the same |
| with twice the background stars | 0.22 % | the same |
| with heavier star and twice the background stars together | 0.28 % | the same |
| without any one of the 22 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7851.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 8 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 32.6 times, with the measured noise; 41.4 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 21.6 per cent of searches, from 12 orbits (9 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 7.1e-05, from 5 sectors. The likeliest other one is 6133768040961947776, 10.6 arcsec away, with 7.1e-05; it would need an eclipse of 81.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 7.1e-05, from 5 sectors. The likeliest other one is 6133768040961947776, 10.6 arcsec away, with 7.1e-05; it would need an eclipse of 81.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.52 to 2.2 g/cm3, and this one has 1.8 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0025 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0001 that the period is another one. The equation alone says 4.3e-35. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.003 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 2.3e-27 with the neighbours' light counted right (the larger of the two; 4.3e-30 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.75 Earth radii, with its error up to 3.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.94, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7851.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7851_TIC-73232401.json](TOI-7851_TIC-73232401.json): machine-readable summary
- [TOI-7851.01_transit_folded_light.csv](TOI-7851.01_transit_folded_light.csv): the numbers that the folded light in TOI-7851.01_transit.svg is drawn with
- [TOI-7851.01_folded-light.csv](TOI-7851.01_folded-light.csv), [TOI-7851.01_transits.csv](TOI-7851.01_transits.csv): folded light curve and individual transits
- [TOI-7851_TIC-73232401_light-curve-files.csv](TOI-7851_TIC-73232401_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
