# Rules and full measurements: TOI-2216

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2216.01 |
|---|---|
| Period (days) | 5.6807828 ± 0.0000062 |
| Middle of a transit (BJD, TDB) | 2458327.6283 ± 0.0020 |
| Length of the transit (hours) | 4.096 ± 0.057 |
| Depth (parts per million) | 2115 ± 77 |
| Radius (Earth radii) | 6.32 +0.31 −0.24 |
| Size of the orbit (AU) | 0.0671 ± 0.0016 |
| Equilibrium temperature, no reflection (K) | 1356 ± 24 |
| Transits measured | 30 |
| Public TRICERATOPS alone (FPP) | FPP 1.46 %, NFPP below 0.0001 %; without 42 pixel-excluded neighbours FPP 1.46 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.7 % |
| With all additions (FPP) | 0.44 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-2216: 1.363 ± 0.064 solar radii, 1.236 ± 0.095 solar masses, 6243 ± 143 K, 546.9 ± 3.1 parsecs away, TESS magnitude 12.03, right ascension 12.07479, declination -68.43931 degrees (epoch 2000.0).

Names of this star: TOI-2216, TIC 39018923, Gaia DR3 and DR4 4702811519209190016, 2MASS J00481794-6826214, WISE J004817.97-682621.4, APASS 33077609, Gaia DR2 4702811519209190016, UCAC4 108-000751. Also written: TOI2216, TIC-39018923, TIC39018923.

Names of the planet: TOI-2216.01, TIC 39018923.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.44 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2216.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 32 transits of which at least half was watched, 30 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 31.4 times, with the measured noise; 41.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 8 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.9 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 5.0 minutes later than halfway between the odd ones, 1.0 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 93.0 per cent of searches, from 37 orbits (33 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.06, permutation p 0.54 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 8.5e-09, from 8 sectors. The likeliest other one is 4702811514913766784, 34.9 arcsec away, with 8.5e-09; it would need an eclipse of 125 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 8.5e-09, from 8 sectors. The likeliest other one is 4702811514913766784, 34.9 arcsec away, with 8.5e-09; it would need an eclipse of 125 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.27 to 0.84 g/cm3, and this one has 0.69 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0044 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 7.7e-05 that the period is another one. The equation alone says 9.5e-140. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0052 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 6.32 Earth radii, with its error up to 6.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.406024 (limit 0.5). classifier score is not an FPP; I also use 7 added TESS sectors (5 newer, 3 to 30 transits, signal-to-noise ratio 8.6 to 31.4), pixel images excluding 9 neighbours, Gaia companion limits (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2216.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2216_TIC-39018923.json](TOI-2216_TIC-39018923.json): machine-readable summary
- [TOI-2216.01_transit_folded_light.csv](TOI-2216.01_transit_folded_light.csv): the numbers that the folded light in TOI-2216.01_transit.svg is drawn with
- [TOI-2216.01_folded-light.csv](TOI-2216.01_folded-light.csv), [TOI-2216.01_transits.csv](TOI-2216.01_transits.csv): folded light curve and individual transits
- [TOI-2216_TIC-39018923_light-curve-files.csv](TOI-2216_TIC-39018923_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
