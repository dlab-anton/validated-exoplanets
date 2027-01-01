# Rules and full measurements: TIC 350475802

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 350475802.91 | TIC 350475802.92 | TIC 350475802.93 |
|---|---|---|---|
| Period (days) | 2.371366 ± 0.000017 | 4.445204 +0.000047 −0.000038 | 1.3917201 ± 0.0000088 |
| Middle of a transit (BJD, TDB) | 2458900.9903 ± 0.0078 | 2458901.8980 ± 0.0058 | 2458900.2750 +0.0060 −0.0049 |
| Length of the transit (hours) | 2.06 ± 0.12 | 2.16 +0.22 −0.17 | 1.41 +0.19 −0.16 |
| Depth (parts per million) | 724 ± 82 | 833 ± 113 | 564 ± 84 |
| Radius (Earth radii) | 2.18 ± 0.15 | 2.31 ± 0.23 | 1.92 ± 0.22 |
| Size of the orbit (AU) | 0.03323 ± 0.00080 | 0.0509 ± 0.0011 | 0.02347 ± 0.00054 |
| Equilibrium temperature, no reflection (K) | 1202 ± 21 | 971 ± 16 | 1430 ± 24 |
| Transits measured | 40 | 24 | 71 |
| Public TRICERATOPS alone (FPP) | FPP 3.6 %, NFPP below 0.0001 %; without 22 pixel-excluded neighbours FPP 3.6 %, NFPP below 0.0001 % | FPP 3.4 %, NFPP below 0.0001 %; without 22 pixel-excluded neighbours FPP 3.4 %, NFPP below 0.0001 % | FPP 5.8 %, NFPP 0.0019 %; without 22 pixel-excluded neighbours FPP 5.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.2 % | 1.3 % | 2.3 % |
| With all additions (FPP) | 0.63 % | 0.68 % | 1.2 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated | validated |

## The star

TIC 350475802: 0.791 ± 0.036 solar radii, 0.886 ± 0.063 solar masses, 5113 ± 111 K, 197.34 ± 0.46 parsecs away, TESS magnitude 11.77, right ascension 176.98132, declination 9.07364 degrees (epoch 2000.0).

Names of this star: TIC 350475802, EPIC 201976005, Gaia DR3 and DR4 3911885595068731520, 2MASS J11475552+0904252, WISE J114755.48+090425.1, APASS 38466046, Gaia DR2 3911885595068731520, SDSS DR9 1237658491741143084, UCAC4 496-057999. Also written: TIC-350475802, TIC350475802, EPIC-201976005, EPIC201976005.

Names of the planets: TIC 350475802.91, EPIC 201976005.91; TIC 350475802.92, EPIC 201976005.92; TIC 350475802.93, EPIC 201976005.93.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.63 % | the same |
| without any one of the 24 rules | | the same |

**Signal 92: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.68 % | the same |
| without any one of the 24 rules | | the same |

**Signal 93: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.2 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 350475802.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 44 transits of which at least half was watched, 40 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 8.8 times, with the measured noise; 11.2 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 19.9 minutes later than halfway between the odd ones, 1.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 74.4 per cent of searches, from 49 orbits (44 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.11, permutation p 0.22 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.5e-05, from 5 sectors. The likeliest other one is 3911885766867423232, 26.6 arcsec away, with 1.9e-05; it would need an eclipse of 2.27 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.5e-05, from 5 sectors. The likeliest other one is 3911885766867423232, 26.6 arcsec away, with 1.9e-05; it would need an eclipse of 2.27 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.056 to 2.6 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0063 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00082 that the period is another one. The equation alone says 3.5e-13. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0064 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.18 Earth radii, with its error up to 2.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE and what others saw show none. But the velocities of Gaia vary (p = 0, goodness 7.8, 30 transits; the test of Katz et al. 2023). One of its 30 single speeds makes that (108.5 +/- 7.7 km/s, 88 km/s from the others); the other 29 agree within their errors (goodness -0.3; a star varies above 4). That is told, and the published limits do not ask for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 12 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

**TIC 350475802.92: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 25 transits of which at least half was watched, 24 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 8.4 times, with the measured noise; 11.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes earlier than halfway between the odd ones, 1.4 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 21.1 per cent of searches, from 30 orbits (18 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.20, permutation p 0.11 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1e-05, from 5 sectors. The likeliest other one is 3911885766867423232, 26.6 arcsec away, with 9.2e-06; it would need an eclipse of 2.73 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1e-05, from 5 sectors. The likeliest other one is 3911885766867423232, 26.6 arcsec away, with 9.2e-06; it would need an eclipse of 2.73 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.07 to 6.1 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0068 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0021 that the period is another one. The equation alone says 2.5e-05. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0069 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.31 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE and what others saw show none. But the velocities of Gaia vary (p = 0, goodness 7.8, 30 transits; the test of Katz et al. 2023). One of its 30 single speeds makes that (108.5 +/- 7.7 km/s, 88 km/s from the others); the other 29 agree within their errors (goodness -0.3; a star varies above 4). That is told, and the published limits do not ask for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 12 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

**TIC 350475802.93: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 76 transits of which at least half was watched, 71 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 7.9 times, with the measured noise; 10.1 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 92.9 per cent of searches, from 79 orbits (65 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.16, permutation p 0.77 over 2000 shuffles, 32 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9962, all other stars together 0.0038, from 5 sectors. The likeliest other one is 3911885796932610432, 15.4 arcsec away, with 0.0025; it would need an eclipse of 99.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9962, all other stars together 0.0038, from 5 sectors. The likeliest other one is 3911885796932610432, 15.4 arcsec away, with 0.0025; it would need an eclipse of 99.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.08 to 14 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0021 that the period is another one. The equation alone says 0.00011. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.92 Earth radii, with its error up to 2.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE and what others saw show none. But the velocities of Gaia vary (p = 0, goodness 7.8, 30 transits; the test of Katz et al. 2023). One of its 30 single speeds makes that (108.5 +/- 7.7 km/s, 88 km/s from the others); the other 29 agree within their errors (goodness -0.3; a star varies above 4). That is told, and the published limits do not ask for it | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 12 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 350475802.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 350475802.92: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 350475802.93: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-350475802.json](TIC-350475802.json): machine-readable summary
- [TIC-350475802.91_transit_folded_light.csv](TIC-350475802.91_transit_folded_light.csv): the numbers that the folded light in TIC-350475802.91_transit.svg is drawn with
- [TIC-350475802.92_transit_folded_light.csv](TIC-350475802.92_transit_folded_light.csv): the numbers that the folded light in TIC-350475802.92_transit.svg is drawn with
- [TIC-350475802.93_transit_folded_light.csv](TIC-350475802.93_transit_folded_light.csv): the numbers that the folded light in TIC-350475802.93_transit.svg is drawn with
- [TIC-350475802.91_folded-light.csv](TIC-350475802.91_folded-light.csv), [TIC-350475802.91_transits.csv](TIC-350475802.91_transits.csv): folded light curve and individual transits
- [TIC-350475802.92_folded-light.csv](TIC-350475802.92_folded-light.csv), [TIC-350475802.92_transits.csv](TIC-350475802.92_transits.csv): folded light curve and individual transits
- [TIC-350475802.93_folded-light.csv](TIC-350475802.93_folded-light.csv), [TIC-350475802.93_transits.csv](TIC-350475802.93_transits.csv): folded light curve and individual transits
- [TIC-350475802_light-curve-files.csv](TIC-350475802_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
