# Rules and full measurements: TOI-6600

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6600.01 |
|---|---|
| Period (days) | 3.8030360 ± 0.0000034 |
| Middle of a transit (BJD, TDB) | 2458604.6465 ± 0.0019 |
| Length of the transit (hours) | 2.791 ± 0.046 |
| Depth (parts per million) | 2172 ± 73 |
| Radius (Earth radii) | 4.34 +0.21 −0.17 |
| Size of the orbit (AU) | 0.0465 ± 0.0012 |
| Equilibrium temperature, no reflection (K) | 1168 ± 27 |
| Transits measured | 40 |
| Public TRICERATOPS alone (FPP) | FPP 1.4 %, NFPP 0.037 %; without 1311 pixel-excluded neighbours FPP 1.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.45 % |
| With all additions (FPP) | 0.23 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6600: 0.949 ± 0.044 solar radii, 0.933 ± 0.081 solar masses, 5357 ± 144 K, 174.63 ± 0.31 parsecs away, TESS magnitude 11.07, right ascension 187.44200, declination -69.65191 degrees (epoch 2000).

Names of this star: TOI-6600, TIC 325647810, Gaia DR3 and DR4 5855554937320535424, 2MASS J12294609-6939068, WISE J122946.08-693906.6, TYC 9232-00919-1, TYC 9232-919-1, APASS 33286096, Gaia DR2 5855554937320535424, UCAC4 102-050929. Also written: TOI6600, TIC-325647810, TIC325647810.

Names of the planet: TOI-6600.01, TIC 325647810.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.23 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6600.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 42 transits of which at least half was watched, 40 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 32.3 times, with the measured noise; 50.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 83.1 per cent of searches, from 45 orbits (38 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.12, permutation p 0.21 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 254 neighbours excluded, 1 not, 0 could not be tested; the odds count those that are left, and give them 4.5e-65 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 2.66 arcsec, 1.5 sigma; a pixel is 18.9 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.28 to 1.8 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 7.2e-05 that the period is another one. The equation alone says 5.8e-174. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0027 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 4.5e-65 with the neighbours' light counted right (the larger of the two; 1.1e-67 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.34 Earth radii, with its error up to 4.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97. El-Badry et al. (2021) list another star, 33 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but the auto-fpp catalogue doubts it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6600.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6600_TIC-325647810.json](TOI-6600_TIC-325647810.json): machine-readable summary
- [TOI-6600.01_transit_folded_light.csv](TOI-6600.01_transit_folded_light.csv): the numbers that the folded light in TOI-6600.01_transit.svg is drawn with
- [TOI-6600.01_folded-light.csv](TOI-6600.01_folded-light.csv), [TOI-6600.01_transits.csv](TOI-6600.01_transits.csv): folded light curve and individual transits
- [TOI-6600_TIC-325647810_light-curve-files.csv](TOI-6600_TIC-325647810_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
