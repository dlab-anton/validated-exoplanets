# Rules and full measurements: KOI-7236

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-7236.01 |
|---|---|
| Period (days) | 14.46211 ± 0.00046 |
| Middle of a transit (BJD, TDB) | 2454970.243 ± 0.027 |
| Length of the transit (hours) | 6.84 ± 0.77 |
| Depth (parts per million) | 88 ± 13 |
| Radius (Earth radii) | 1.77 ± 0.20 |
| Size of the orbit (AU) | 0.1213 ± 0.0031 |
| Equilibrium temperature, no reflection (K) | 1026 ± 22 |
| Transits measured | 85 |
| Public TRICERATOPS alone (FPP) | FPP 0.35 %, NFPP 0.081 %; without 18 pixel-excluded neighbours FPP 0.27 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.18 % |
| With all additions (FPP) | 0.17 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-7236: 1.875 ± 0.096 solar radii, 1.133 ± 0.091 solar masses, 5410 ± 130 K, 1498 ± 32 parsecs away, TESS magnitude 14.21, right ascension 294.29366, declination 46.62947 degrees (epoch 2000).

Names of this star: KOI-7236, KIC 9837013, TIC 270958153, Gaia DR3 and DR4 2128148568529428352, 2MASS J19371047+4637462, WISE J193710.47+463746.0, Gaia DR2 2128148568529428352, UCAC4 684-069093. Also written: KOI7236, KIC-9837013, KIC9837013, TIC-270958153, TIC270958153.

Names of the planet: KOI-7236.01, KIC 9837013.01, TIC 270958153.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 32 % | **candidate** |
| without what others wrote | 0.17 % | the same |
| with larger errors of the light curve | 0.23 % | the same |
| with a heavier star | 0.25 % | the same |
| with a lighter star | 0.102 % | the same |
| with circular orbits | 0.02 % | the same |
| with half the background stars | 0.17 % | the same |
| with twice the background stars | 0.18 % | the same |
| with the colours that TRICERATOPS itself uses | 0.17 % | the same |
| with heavier star and larger errors together | 0.34 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-7236.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 90 transits of which at least half was watched, 85 of them well enough to be measured alone | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 7.8 times, with the measured noise; 10.2 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.4 sigma apart | Rowe et al. 2014, section 5.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 8.2 per cent of searches, from 100 orbits (89 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.28, permutation p 0.92 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9945, all other stars together 0.0055, from the place that the Kepler project measured (DR25). The likeliest other one is 2128148568529425408, 12.4 arcsec away, with 0.0024; it would need an eclipse of 0.36 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9945, all other stars together 0.0055, from the place that the Kepler project measured (DR25). The likeliest other one is 2128148568529425408, 12.4 arcsec away, with 0.0024; it would need an eclipse of 0.36 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.0035 to 0.75 g/cm3, and this one has 0.24 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0017 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0011 that the period is another one. The equation alone says 1.9e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | chance of Kepler instrumental noise is 0.00116 (limit 0.01; 95th percentile 0.881 with Burke et al. 2019 section 5 MES scatter 0.8 and reflection at MES 7.5), from Kepler DR25 (92 transits, MES 7.88, score 0.93) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0019 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 1.77 Earth radii, with its error up to 2.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.438587 (limit 0.5); Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.02 (limit 0.015). same Kepler light (85 transits); classifier score is not an FPP; Kepler final vetting candidate (score 0.933); noise test 0.12 percent (limit 1 percent); my test on false positives with such scores is still open (author); same 85 transits; BEB part 0.014, including 0.01 at double period; on-target pixels (share 0.9945, 37 neighbours excluded) and odd-even depths (1.4 sigma); without pixels FPP rises to 0.322; my FPP 0.17 percent still differs (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 74 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-7236.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-7236_TIC-270958153.json](KOI-7236_TIC-270958153.json): machine-readable summary
- [KOI-7236.01_transit_folded_light.csv](KOI-7236.01_transit_folded_light.csv): the numbers that the folded light in KOI-7236.01_transit.svg is drawn with
- [KOI-7236.01_folded-light.csv](KOI-7236.01_folded-light.csv), [KOI-7236.01_transits.csv](KOI-7236.01_transits.csv): folded light curve and individual transits
- [KOI-7236_TIC-270958153_light-curve-files.csv](KOI-7236_TIC-270958153_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
