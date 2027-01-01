# Rules and full measurements: TOI-6826

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-6826.01 | TOI-6826.91 |
|---|---|---|
| Period (days) | 6.4375245 ± 0.0000095 | 12.688151 +0.000052 −0.000039 |
| Middle of a transit (BJD, TDB) | 2458330.1259 ± 0.0027 | 2458328.4009 ± 0.0049 |
| Length of the transit (hours) | 2.707 ± 0.089 | 3.52 ± 0.15 |
| Depth (parts per million) | 858 ± 43 | 789 ± 55 |
| Radius (Earth radii) | 2.17 +0.10 −0.09 | 2.14 ± 0.11 |
| Size of the orbit (AU) | 0.0632 ± 0.0014 | 0.0987 ± 0.0023 |
| Equilibrium temperature, no reflection (K) | 849 ± 15 | 679 ± 12 |
| Transits measured | 143 | 64 |
| Public TRICERATOPS alone (FPP) | FPP 4.3 %, NFPP 0.0011 %; without 38 pixel-excluded neighbours FPP 4.3 %, NFPP below 0.0001 % | FPP 4.8 %, NFPP 0.03 %; without 38 pixel-excluded neighbours FPP 4.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.6 % | 1.8 % |
| With all additions (FPP) | 0.83 % | 0.94 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TOI-6826: 0.739 ± 0.034 solar radii, 0.820 ± 0.058 solar masses, 5147 ± 117 K, 232.19 ± 0.59 parsecs away, TESS magnitude 12.19, right ascension 70.37148, declination -60.40751 degrees (epoch 2000).

Names of this star: TOI-6826, TIC 55450156, Gaia DR3 and DR4 4677777013834625280, 2MASS J04412916-6024270, WISE J044129.18-602427.1, APASS 29816787, Gaia DR2 4677777013834625280, UCAC4 148-004622. Also written: TOI6826, TIC-55450156, TIC55450156.

Names of the planets: TOI-6826.01, TIC 55450156.01; TOI-6826.91, TIC 55450156.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.83 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.94 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-6826.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 145 transits of which at least half was watched, 143 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 21.9 times, with the measured noise; 28.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 19 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 6.0 minutes earlier than halfway between the odd ones, 1.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 61.9 per cent of searches, from 178 orbits (134 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.32, permutation p 0.96 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.999, all other stars together 0.001, from 42 sectors. The likeliest other one is 4677777013833218816, 10.1 arcsec away, with 0.00075; it would need an eclipse of 58.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.999, all other stars together 0.001, from 42 sectors. The likeliest other one is 4677777013833218816, 10.1 arcsec away, with 0.00075; it would need an eclipse of 58.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.18 to 3.2 g/cm3, and this one has 2.9 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0083 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00016 that the period is another one. The equation alone says 5e-108. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0088 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.17 Earth radii, with its error up to 2.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TOI-6826.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 70 transits of which at least half was watched, 64 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 15.2 times, with the measured noise; 20.2 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 10 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 24.0 minutes later than halfway between the odd ones, 2.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 78.4 per cent of searches, from 97 orbits (69 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.04, permutation p 0.51 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 5.3e-05, from 36 sectors. The likeliest other one is 4677777013833218816, 10.1 arcsec away, with 2.8e-05; it would need an eclipse of 54.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 5.3e-05, from 36 sectors. The likeliest other one is 4677777013833218816, 10.1 arcsec away, with 2.8e-05; it would need an eclipse of 54.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.11 to 2.8 g/cm3, and this one has 2.9. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0094 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00036 that the period is another one. The equation alone says 2.1e-47. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.14 Earth radii, with its error up to 2.2 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-6826.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TOI-6826.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-6826_TIC-55450156.json](TOI-6826_TIC-55450156.json): machine-readable summary
- [TOI-6826.01_transit_folded_light.csv](TOI-6826.01_transit_folded_light.csv): the numbers that the folded light in TOI-6826.01_transit.svg is drawn with
- [TOI-6826.91_transit_folded_light.csv](TOI-6826.91_transit_folded_light.csv): the numbers that the folded light in TOI-6826.91_transit.svg is drawn with
- [TOI-6826.01_folded-light.csv](TOI-6826.01_folded-light.csv), [TOI-6826.01_transits.csv](TOI-6826.01_transits.csv): folded light curve and individual transits
- [TOI-6826.91_folded-light.csv](TOI-6826.91_folded-light.csv), [TOI-6826.91_transits.csv](TOI-6826.91_transits.csv): folded light curve and individual transits
- [TOI-6826_TIC-55450156_light-curve-files.csv](TOI-6826_TIC-55450156_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
