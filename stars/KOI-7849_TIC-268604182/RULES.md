# Rules and full measurements: KOI-7849

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-7849.01 |
|---|---|
| Period (days) | 5.026258 ± 0.000086 |
| Middle of a transit (BJD, TDB) | 2454968.569 ± 0.012 |
| Length of the transit (hours) | 4.23 ± 0.31 |
| Depth (parts per million) | 80 ± 11 |
| Radius (Earth radii) | 1.48 ± 0.15 |
| Size of the orbit (AU) | 0.0619 ± 0.0016 |
| Equilibrium temperature, no reflection (K) | 1501 ± 38 |
| Transits measured | 241 |
| Public TRICERATOPS alone (FPP) | FPP 2.4 %, NFPP 0.013 %; without 39 pixel-excluded neighbours FPP 2.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.52 % |
| With all additions (FPP) | 1.4 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-7849: 1.642 ± 0.086 solar radii, 1.25 ± 0.10 solar masses, 6042 ± 173 K, 1557 ± 36 parsecs away, TESS magnitude 14.35, right ascension 299.14663, declination 43.45983 degrees (epoch 2000.0).

Names of this star: KOI-7849, KIC 7778664, TIC 268604182, Gaia DR3 and DR4 2075972137594356224, 2MASS J19563519+4327354, WISE J195635.19+432735.6, Gaia DR2 2075972137594356224, UCAC4 668-083293. Also written: KOI7849, KIC-7778664, KIC7778664, TIC-268604182, TIC268604182.

Names of the planet: KOI-7849.01, KIC 7778664.01, TIC 268604182.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.4 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-7849.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 259 transits of which at least half was watched, 241 of them well enough to be measured alone | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 7.5 times, with the measured noise; 9.5 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.7 sigma apart | Rowe et al. 2014, section 5.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 65.9 per cent of searches, from 276 orbits (218 orbits at its phase) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.08, permutation p 0.28 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 104 neighbours excluded, 0 not, 23 could not be tested; the odds count those that are left, and give them 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 3.25 arcsec, 1.7 sigma; a pixel is 3.9 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.012 to 0.85 g/cm3, and this one has 0.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.002 that the period is another one. The equation alone says 8.1e-07. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | in Kepler DR25 the period is 5.03 days (at most 12 days, score 0.92), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 1.48 Earth radii, with its error up to 1.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.00426534 (limit 0.5). same Kepler light (241 transits); classifier score is not an FPP; Kepler final vetting candidate (score 0.921); noise test outside the noise region (period 5.03 days, at most 12 days); my test on false positives with such scores is still open (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 56 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-7849.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-7849_TIC-268604182.json](KOI-7849_TIC-268604182.json): machine-readable summary
- [KOI-7849.01_transit_folded_light.csv](KOI-7849.01_transit_folded_light.csv): the numbers that the folded light in KOI-7849.01_transit.svg is drawn with
- [KOI-7849.01_folded-light.csv](KOI-7849.01_folded-light.csv), [KOI-7849.01_transits.csv](KOI-7849.01_transits.csv): folded light curve and individual transits
- [KOI-7849_TIC-268604182_light-curve-files.csv](KOI-7849_TIC-268604182_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
