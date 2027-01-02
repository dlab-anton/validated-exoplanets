# Rules and full measurements: KOI-7506

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | KOI-7506.01 |
|---|---|
| Period (days) | 11.84312 ± 0.00028 |
| Middle of a transit (BJD, TDB) | 2454971.040 +0.014 −0.017 |
| Length of the transit (hours) | 6.59 ± 0.31 |
| Depth (parts per million) | 200 ± 23 |
| Radius (Earth radii) | 2.45 ± 0.19 |
| Size of the orbit (AU) | 0.1075 ± 0.0026 |
| Equilibrium temperature, no reflection (K) | 1106 ± 24 |
| Transits measured | 51 |
| Public TRICERATOPS alone (FPP) | FPP 0.42 %, NFPP below 0.0001 %; without 12 pixel-excluded neighbours FPP 0.42 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.27 % |
| With all additions (FPP) | 0.17 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

KOI-7506: 1.72 ± 0.10 solar radii, 1.186 ± 0.094 solar masses, 5731 ± 135 K, 1961 ± 64 parsecs away, TESS magnitude 14.71, right ascension 293.49561, declination 50.48067 degrees (epoch 2000.0).

Names of this star: KOI-7506, KIC 12016243, TIC 26885539, Gaia DR3 and DR4 2135881365085825664, 2MASS J19335894+5028503, WISE J193358.94+502850.2, APASS 55236792, Gaia DR2 2135881365085825664, UCAC4 703-066522. Also written: KOI7506, KIC-12016243, KIC12016243, TIC-26885539, TIC26885539.

Names of the planet: KOI-7506.01, KIC 12016243.01, TIC 26885539.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.18 % | the same |
| without what others wrote | 0.17 % | the same |
| with larger errors of the light curve | 0.21 % | the same |
| with a heavier star | 0.31 % | the same |
| with a lighter star | 0.11 % | the same |
| with circular orbits | 0.00057 % | the same |
| with half the background stars | 0.18 % | the same |
| with twice the background stars | 0.19 % | the same |
| with the colours that TRICERATOPS itself uses | 0.19 % | the same |
| with heavier star and larger errors together | 0.35 % | the same |
| without any one of the 25 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**KOI-7506.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 56 transits of which at least half was watched, 51 of them well enough to be measured alone. Transit 96 is spoiled and was excluded | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| the signal is at least 7 times the noise | holds | 9.0 times, with the measured noise; 12.3 times with the formal error, as the limit is meant | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.7 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.2 sigma apart | Rowe et al. 2014, section 5.5 |
| the times of odd and even transits fit one period | holds | the even ones come 0.0 minutes earlier than halfway between the odd ones, 0.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 55.3 per cent of searches, from 62 orbits (54 orbits at its phase). Exact interval 0.50103 to 0.6032 after 1200 shifts | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.4.1.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.40, permutation p 0.98 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 27 neighbours excluded, 0 not, 7 could not be tested; the odds count those that are left, and give them 7.5e-05 (7.5e-05 with the neighbours' light counted right, the larger of the two; 4.2e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | offset 1.25 arcsec, 1.4 sigma; a pixel is 4.0 arcsec wide | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.013 to 0.45 g/cm3, and this one has 0.33 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0017 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00072 that the period is another one. The equation alone says 4.2e-13. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| the dip is not instrumental noise | holds | in Kepler DR25 the period is 11.84 days (at most 12 days, score 1.00), outside the Kepler instrumental false-alarm region of Burke et al. (2019) | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), sections 3 and 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0018 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 7.5e-05 with the neighbours' light counted right (the larger of the two; 4.2e-07 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | Rowe et al. 2014, section 2 |
| it is smaller than 8 Earth radii | holds | 2.45 Earth radii, with its error up to 2.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2023 (J/AJ/166/28/table11) Score2 0.0187726 (limit 0.5); Morton et al. 2016 (J/ApJ/822/86/table6) FPP 0.002 (limit 0.015). same Kepler light (51 transits); classifier score is not an FPP; Kepler final vetting candidate (score 1.000); noise test outside the noise region (period 11.84 days, at most 12 days); my test on false positives with such scores is still open (author) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 56 times in a row. It is left alone for 11 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of KOI-7506.01: covered by exam 3 (Kepler) (29 December 2026). Planets were planted into the real light of 2,600 stars, and nobody knew the truth before the programs were frozen. Of 1343 periods that passed, 2 were wrong (at most 0.54 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [KOI-7506_TIC-26885539.json](KOI-7506_TIC-26885539.json): machine-readable summary
- [KOI-7506.01_transit_folded_light.csv](KOI-7506.01_transit_folded_light.csv): the numbers that the folded light in KOI-7506.01_transit.svg is drawn with
- [KOI-7506.01_folded-light.csv](KOI-7506.01_folded-light.csv), [KOI-7506.01_transits.csv](KOI-7506.01_transits.csv): folded light curve and individual transits
- [KOI-7506_TIC-26885539_light-curve-files.csv](KOI-7506_TIC-26885539_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
