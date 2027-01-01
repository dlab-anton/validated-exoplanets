# Rules and full measurements: KOI-5336

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-5336.01 |
|---|---|
| Period (days) | 265.697 ± 0.011 |
| Middle of a transit (BJD, TDB) | 2455000.153 +0.044 −0.034 |
| Length of the transit (hours) | 19.28 ± 0.58 |
| Depth (parts per million) | 237 ± 26 |
| Radius (Earth radii) | 2.83 ± 0.18 |
| Size of the orbit (AU) | 0.890 ± 0.019 |
| Equilibrium temperature, no reflection (K) | 427.8 ± 7.1 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 0.43 %, NFPP below 0.0001 %; without 7 pixel-excluded neighbours FPP 0.43 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.24 % |
| With all additions (FPP) | 0.23 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | candidate, withdrawn |

## The star

KOI-5336: 1.767 ± 0.085 solar radii, 1.359 ± 0.091 solar masses, 6298 ± 136 K, 1121 ± 14 parsecs away, TESS magnitude 13.06, right ascension 286.79755, declination 42.42092 degrees (epoch 2000).

Names of this star: KOI-5336, KIC 6934045, TIC 158316820, Gaia DR3 and DR4 2105474061782186112, 2MASS J19071141+4225152, WISE J190711.41+422515.1, APASS 52411383, Gaia DR2 2105474061782186112, UCAC4 663-072693. Also written: KOI5336, KIC-6934045, KIC6934045, TIC-158316820, TIC158316820.

Names of the planet: KOI-5336.01, KIC 6934045.01, TIC 158316820.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: candidate**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.23 % | the same |
| without the rule “the dip is not instrumental noise” | 0.23 % | **validated** |
| without any one of the other 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-5336.01: candidate**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 5 transits used | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 10.1 times, with the measured noise; 25.7 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 26.0 minutes later than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 80.4 per cent of searches, from 6 orbits (4 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.09, permutation p 0.25 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 8.3e-05, from the place that the Kepler project measured (DR25). The likeliest other one is 2105474057482376576, 14.5 arcsec away, with 8.3e-05; it would need an eclipse of 1.43e+03 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 8.3e-05, from the place that the Kepler project measured (DR25). The likeliest other one is 2105474057482376576, 14.5 arcsec away, with 8.3e-05; it would need an eclipse of 1.43e+03 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.0087 to 0.34 g/cm3, and this one has 0.35. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0023 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00071 that the period is another one. The equation alone says 3.5e-06. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | does not hold | chance of Kepler instrumental noise is 0.187 (limit 0.01; 95th percentile 0.756 with Burke et al. 2019 section 5 MES scatter 0.8 and reflection at MES 7.5), from Kepler DR25 (5 transits, MES 8.32, score 0.50) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.003 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 2.83 Earth radii, with its error up to 3.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.98, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-21 (10.5281/zenodo.25510059) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.00665628 (limit 0.5); Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.003 (limit 0.015). same Kepler light (5 transits); classifier score is not an FPP; Kepler final vetting candidate (score 0.502); noise test 18.7 percent (above the 1 percent limit); my test on false positives with such scores is still open (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 18 sources before the first publication on 2026-12-21 (10.5281/zenodo.25510059) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 13 times in a row. It is left alone for 8 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-5336.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-5336_TIC-158316820.json](KOI-5336_TIC-158316820.json): machine-readable summary
- [KOI-5336.01_transit_folded_light.csv](KOI-5336.01_transit_folded_light.csv): the numbers that the folded light in KOI-5336.01_transit.svg is drawn with
- [KOI-5336.01_folded-light.csv](KOI-5336.01_folded-light.csv), [KOI-5336.01_transits.csv](KOI-5336.01_transits.csv): folded light curve and individual transits
- [KOI-5336_TIC-158316820_light-curve-files.csv](KOI-5336_TIC-158316820_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
