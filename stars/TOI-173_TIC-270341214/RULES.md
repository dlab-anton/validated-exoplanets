# Rules and full measurements: TOI-173

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-173.02 |
|---|---|
| Period (days) | 9.170190 ± 0.000023 |
| Middle of a transit (BJD, TDB) | 2458329.2921 ± 0.0038 |
| Length of the transit (hours) | 5.32 ± 0.16 |
| Depth (parts per million) | 323 ± 24 |
| Radius (Earth radii) | 2.76 ± 0.13 |
| Size of the orbit (AU) | 0.0930 ± 0.0023 |
| Equilibrium temperature, no reflection (K) | 1250 ± 24 |
| Transits measured | 21 |
| Public TRICERATOPS alone (FPP) | FPP 1.6 %, NFPP 0.00019 %; without 57 pixel-excluded neighbours FPP 1.6 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.51 % |
| With all additions (FPP) | 0.24 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-173: 1.448 ± 0.069 solar radii, 1.34 ± 0.11 solar masses, 6564 ± 161 K, 150.19 ± 0.26 parsecs away, TESS magnitude 8.88, right ascension 33.45825, declination -80.58279 degrees (epoch 2000).

Names of this star: TOI-173, HD 14603, HIP 10389, TIC 270341214, Gaia DR3 and DR4 4631997507182253184, 2MASS J02134999-8034581, WISE J021350.08-803457.8, TYC 9357-01044-1, TYC 9357-1044-1, APASS 35211106, Gaia DR2 4631997507182253184, UCAC4 048-001292. Also written: TOI173, HD-14603, HD14603, HIP-10389, HIP10389, TIC-270341214, TIC270341214.

Names of the planet: TOI-173.02, TIC 270341214.02.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 02: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.24 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-173.02: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits of which at least half was watched, 21 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.6 times, with the measured noise; 29.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 8.0 minutes earlier than halfway between the odd ones, 1.2 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 27.1 per cent of searches, from 32 orbits (19 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 9.6e-05, from 9 sectors. The likeliest other one is 4631997502886840192, 13.1 arcsec away, with 7.4e-05; it would need an eclipse of 56.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 9.6e-05, from 9 sectors. The likeliest other one is 4631997502886840192, 13.1 arcsec away, with 7.4e-05; it would need an eclipse of 56.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.014 to 0.54 g/cm3, and this one has 0.62. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0024 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00046 that the period is another one. The equation alone says 4.3e-31. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0028 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 1.6e-12 with the neighbours' light counted right (the larger of the two; 9.4e-16 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.76 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-14 (10.5281/zenodo.25205466) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-14 (10.5281/zenodo.25205466) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 18 sources before the first publication on 2026-12-14 (10.5281/zenodo.25205466) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-173.02: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-173_TIC-270341214.json](TOI-173_TIC-270341214.json): machine-readable summary
- [TOI-173.02_transit_folded_light.csv](TOI-173.02_transit_folded_light.csv): the numbers that the folded light in TOI-173.02_transit.svg is drawn with
- [TOI-173.02_folded-light.csv](TOI-173.02_folded-light.csv), [TOI-173.02_transits.csv](TOI-173.02_transits.csv): folded light curve and individual transits
- [TOI-173_TIC-270341214_light-curve-files.csv](TOI-173_TIC-270341214_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
