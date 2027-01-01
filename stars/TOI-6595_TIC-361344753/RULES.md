# Rules and full measurements: TOI-6595

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6595.01 |
|---|---|
| Period (days) | 7.513903 ± 0.000013 |
| Middle of a transit (BJD, TDB) | 2458546.6971 ± 0.0032 |
| Length of the transit (hours) | 2.390 ± 0.070 |
| Depth (parts per million) | 1393 ± 89 |
| Radius (Earth radii) | 3.43 ± 0.22 |
| Size of the orbit (AU) | 0.0724 ± 0.0020 |
| Equilibrium temperature, no reflection (K) | 872 ± 18 |
| Transits measured | 18 |
| Public TRICERATOPS alone (FPP) | FPP 3.9 %, NFPP 1.8 %; without 1040 pixel-excluded neighbours FPP 2.1 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.8 % |
| With all additions (FPP) | 0.46 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-6595: 0.864 ± 0.041 solar radii, 0.890 ± 0.079 solar masses, 5240 ± 139 K, 150.43 ± 0.23 parsecs away, TESS magnitude 10.97, right ascension 143.94590, declination -60.08372 degrees (epoch 2000.0).

Names of this star: TOI-6595, TIC 361344753, Gaia DR3 and DR4 5305254727731531648, 2MASS J09354701-6005013, WISE J093546.99-600500.8, APASS 30128758, Gaia DR2 5305254727731531648, UCAC4 150-028744. Also written: TOI6595, TIC-361344753, TIC361344753.

Names of the planet: TOI-6595.01, TIC 361344753.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.46 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6595.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 19 transits of which at least half was watched, 18 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 17.4 times, with the measured noise; 23.7 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 4.0 minutes later than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 32.4 per cent of searches, from 24 orbits (18 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9978, all other stars together 0.0022, from 4 sectors. The likeliest other one is 5305254727710179840, 10.2 arcsec away, with 0.00059; it would need an eclipse of 90.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9978, all other stars together 0.0022, from 4 sectors. The likeliest other one is 5305254727710179840, 10.2 arcsec away, with 0.00059; it would need an eclipse of 90.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.6 to 6.3 g/cm3, and this one has 1.9 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0046 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00036 that the period is another one. The equation alone says 1.1e-47. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0049 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 3.1e-17 with the neighbours' light counted right (the larger of the two; 4.4e-20 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.43 Earth radii, with its error up to 3.7 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.94, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6595.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6595_TIC-361344753.json](TOI-6595_TIC-361344753.json): machine-readable summary
- [TOI-6595.01_transit_folded_light.csv](TOI-6595.01_transit_folded_light.csv): the numbers that the folded light in TOI-6595.01_transit.svg is drawn with
- [TOI-6595.01_folded-light.csv](TOI-6595.01_folded-light.csv), [TOI-6595.01_transits.csv](TOI-6595.01_transits.csv): folded light curve and individual transits
- [TOI-6595_TIC-361344753_light-curve-files.csv](TOI-6595_TIC-361344753_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
