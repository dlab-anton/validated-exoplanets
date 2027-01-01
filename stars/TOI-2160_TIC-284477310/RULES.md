# Rules and full measurements: TOI-2160

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-2160.01 |
|---|---|
| Period (days) | 2.2390509 ± 0.0000033 |
| Middle of a transit (BJD, TDB) | 2458685.3724 ± 0.0019 |
| Length of the transit (hours) | 1.632 +0.041 −0.035 |
| Depth (parts per million) | 451 ± 20 |
| Radius (Earth radii) | 2.95 ± 0.18 |
| Size of the orbit (AU) | 0.03525 ± 0.00092 |
| Equilibrium temperature, no reflection (K) | 1733 ± 32 |
| Transits measured | 222 |
| Public TRICERATOPS alone (FPP) | FPP 3.5 %, NFPP 0.00022 %; without 122 pixel-excluded neighbours FPP 3.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.6 % |
| With all additions (FPP) | 0.79 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-2160: 1.243 ± 0.059 solar radii, 1.161 ± 0.095 solar masses, 6049 ± 145 K, 241.92 ± 0.62 parsecs away, TESS magnitude 10.61, right ascension 291.12612, declination 56.88127 degrees (epoch 2000.0).

Names of this star: TOI-2160, TIC 284477310, Gaia DR3 and DR4 2141998360586355712, 2MASS J19243027+5652525, WISE J192430.24+565252.6, TYC 3929-01267-1, TYC 3929-1267-1, APASS 57445825, Gaia DR1 2141998356287728768, Gaia DR2 2141998360586355712, UCAC4 735-062930. Also written: TOI2160, TIC-284477310, TIC284477310.

Names of the planet: TOI-2160.01, TIC 284477310.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.88 % | the same |
| without what others wrote | 0.79 % | the same |
| with larger errors of the light curve | 0.89 % | the same |
| with a heavier star | 0.71 % | the same |
| with a lighter star | 1.2 % | the same |
| with circular orbits | 0.82 % | the same |
| with half the background stars | 0.77 % | the same |
| with twice the background stars | 0.79 % | the same |
| with lighter star and larger errors together | 1.3 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-2160.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 233 transits of which at least half was watched, 222 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 25.0 times, with the measured noise; 32.9 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 24 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 1.2 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 41.7 per cent of searches, from 252 orbits (230 orbits at its phase). Exact interval 0.36662 to 0.46793 after 1200 shifts. At phase 0.5 the dip in the transit-protected TESS SPOC light is 26.4 ± 14.2 ppm (1.86 formal sigma, 7.11 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.10, permutation p 0.23 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 5.7e-05, from 24 sectors. The likeliest other one is 2141998425007959936, 23.7 arcsec away, with 3e-05; it would need an eclipse of 17.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 5.7e-05, from 24 sectors. The likeliest other one is 2141998425007959936, 23.7 arcsec away, with 3e-05; it would need an eclipse of 17.2 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.33 to 5.8 g/cm3, and this one has 0.85 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0079 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00013 that the period is another one. The equation alone says 2.6e-129. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0085 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.95 Earth radii, with its error up to 3.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.852527 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout; spectra: vizier.cfa.harvard.edu: redirect loop | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-2160.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-2160_TIC-284477310.json](TOI-2160_TIC-284477310.json): machine-readable summary
- [TOI-2160.01_transit_folded_light.csv](TOI-2160.01_transit_folded_light.csv): the numbers that the folded light in TOI-2160.01_transit.svg is drawn with
- [TOI-2160.01_folded-light.csv](TOI-2160.01_folded-light.csv), [TOI-2160.01_transits.csv](TOI-2160.01_transits.csv): folded light curve and individual transits
- [TOI-2160_TIC-284477310_light-curve-files.csv](TOI-2160_TIC-284477310_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
