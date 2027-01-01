# Rules and full measurements: KOI-4037

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-4037.01 |
|---|---|
| Period (days) | 215.9555 ± 0.0018 |
| Middle of a transit (BJD, TDB) | 2455104.3527 ± 0.0065 |
| Length of the transit (hours) | 8.34 ± 0.19 |
| Depth (parts per million) | 385 ± 22 |
| Radius (Earth radii) | 2.61 ± 0.16 |
| Size of the orbit (AU) | 0.748 ± 0.016 |
| Equilibrium temperature, no reflection (K) | 384.9 ± 6.2 |
| Transits measured | 7 |
| Public TRICERATOPS alone (FPP) | FPP 2.7 %, NFPP below 0.0001 %; without 43 pixel-excluded neighbours FPP 2.7 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.4 % |
| With all additions (FPP) | 0.76 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-4037: 1.229 ± 0.058 solar radii, 1.195 ± 0.082 solar masses, 6229 ± 137 K, 586.6 ± 3.6 parsecs away, TESS magnitude 12.46, right ascension 300.94569, declination 44.16468 degrees (epoch 2000.0).

Names of this star: KOI-4037, KIC 8264402, TIC 185058067, Gaia DR3 and DR4 2076065419976368896, 2MASS J20034696+4409529, WISE J200346.97+440952.9, APASS 52498520, Gaia DR2 2076065419976368896, NOMAD1 1341-0386733, SPOCS 3781, UCAC4 671-082624, USNO-A2.0 1275-13239681, [MKS2009] 57. Also written: KOI4037, KIC-8264402, KIC8264402, TIC-185058067, TIC185058067.

Names of the planet: KOI-4037.01, KIC 8264402.01, TIC 185058067.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.76 % | the same |
| without any one of the 25 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-4037.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits used | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 18.2 times, with the measured noise; 33.6 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best, and each transit has a time of its own | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 25.8 minutes later than halfway between the odd ones, 0.5 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 57.9 per cent of searches, from 11 orbits (7 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.03, permutation p 0.37 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00019, from the place that the Kepler project measured (DR25). The likeliest other one is 2076065424281685760, 13.9 arcsec away, with 0.00015; it would need an eclipse of 52.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00019, from the place that the Kepler project measured (DR25). The likeliest other one is 2076065424281685760, 13.9 arcsec away, with 0.00015; it would need an eclipse of 52.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.18 to 3.8 g/cm3, and this one has 0.91 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0076 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 3e-25. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | in Kepler DR25 the MES is 16.39 (at least 15, score 0.96), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0089 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 2.61 Earth radii, with its error up to 2.8 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so, but published tables of FPP and seven published catalogues of Kepler planets doubt it without settling it | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.2 (limit 0.015); Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.975733 (limit 0.5). same 7 transits; EB/HEB part 0.104; Gaia star radius 1.23 ± 0.06 vs their 1.68 (+0.65/-0.35) solar radii; odd/even 0.1 sigma, no second eclipse (noise 57.9%); public TRICERATOPS 0.0271, with Gaia 0.0145; my FPP 0.76 percent still differs (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 31 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-4037.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-4037_TIC-185058067.json](KOI-4037_TIC-185058067.json): machine-readable summary
- [KOI-4037.01_transit_folded_light.csv](KOI-4037.01_transit_folded_light.csv): the numbers that the folded light in KOI-4037.01_transit.svg is drawn with
- [KOI-4037.01_folded-light.csv](KOI-4037.01_folded-light.csv), [KOI-4037.01_transits.csv](KOI-4037.01_transits.csv): folded light curve and individual transits
- [KOI-4037_TIC-185058067_light-curve-files.csv](KOI-4037_TIC-185058067_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
