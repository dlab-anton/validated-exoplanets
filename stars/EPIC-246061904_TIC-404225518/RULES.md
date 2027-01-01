# Rules and full measurements: EPIC 246061904

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 246061904.01 | EPIC 246061904.91 |
|---|---|---|
| Period (days) | 7.084098 ± 0.000013 | 3.394769 ± 0.000028 |
| Middle of a transit (BJD, TDB) | 2457740.01977 ± 0.00069 | 2457739.6264 ± 0.0019 |
| Length of the transit (hours) | 2.957 ± 0.057 | 2.314 ± 0.093 |
| Depth (parts per million) | 2837 ± 60 | 706 ± 42 |
| Radius (Earth radii) | 3.85 +0.21 −0.14 | 1.95 ± 0.10 |
| Size of the orbit (AU) | 0.0647 ± 0.0017 | 0.0394 ± 0.0011 |
| Equilibrium temperature, no reflection (K) | 756 ± 15 | 968 ± 20 |
| Transits measured | 6 | 13 |
| Public TRICERATOPS alone (FPP) | FPP 1.3 %, NFPP below 0.0001 %; without 2 pixel-excluded neighbours FPP 1.3 %, NFPP below 0.0001 % | FPP 3.1 %, NFPP 0.34 %; without 1 pixel-excluded neighbours FPP 2.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.4 % | 1.1 % |
| With all additions (FPP) | 0.22 % | 0.61 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

EPIC 246061904: 0.742 ± 0.040 solar radii, 0.726 ± 0.064 solar masses, 4634 ± 118 K, 307.6 ± 1.5 parsecs away, TESS magnitude 13.24, right ascension 346.04230, declination -7.98243 degrees (epoch 2000).

Names of this star: EPIC 246061904, TIC 404225518, Gaia DR3 and DR4 2607472175796097920, 2MASS J23041014-0758567, WISE J230410.17-075856.9, Gaia DR2 2607472175796097920, SDSS DR9 1237680262383599722, UCAC4 411-136736. Also written: EPIC-246061904, EPIC246061904, TIC-404225518, TIC404225518.

Names of the planets: EPIC 246061904.01, TIC 404225518.01; EPIC 246061904.91, TIC 404225518.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 11 % | **candidate** |
| without what others wrote | 0.22 % | the same |
| with larger errors of the light curve | 0.16 % | the same |
| with a heavier star | 0.25 % | the same |
| with a lighter star | 0.14 % | the same |
| with circular orbits | 0.1001 % | the same |
| with half the background stars | 0.13 % | the same |
| with twice the background stars | 0.13 % | the same |
| with the colours that TRICERATOPS itself uses | 0.25 % | the same |
| with heavier star and larger errors together | 0.25 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.61 % | the same |
| with larger errors of the light curve | 0.62 % | the same |
| with a heavier star | 0.91 % | the same |
| with a lighter star | 0.32 % | the same |
| with circular orbits | 0.42 % | the same |
| with half the background stars | 0.59 % | the same |
| with twice the background stars | 0.61 % | the same |
| with the colours that TRICERATOPS itself uses | 0.66 % | the same |
| with heavier star and larger errors together | 0.91 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 246061904.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 16 transits of which at least half was watched, 6 of them well enough to be measured alone, 11 by K2, 5 more by TESS, as deep | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 47.5 times, with the measured noise; 74.7 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 2.1 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 0.8 minutes later than halfway between the odd ones, 0.2 sigma (worked out from the single transit times in the record) | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 83.8 per cent of searches, from 12 orbits (7 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.06, permutation p 0.57 over 2000 shuffles, 31 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 5.1e-05, from 8 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll (campaign 19: no position along the roll). The likeliest other one is 2607472175796097792, 16.1 arcsec away, with 5.1e-05; it would need an eclipse of 0.709 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 5.1e-05, from 8 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll (campaign 19: no position along the roll). The likeliest other one is 2607472175796097792, 16.1 arcsec away, with 5.1e-05; it would need an eclipse of 0.709 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.36 to 2.8 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0022 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 3.5e-05 that the period is another one. The equation alone says 4.2e-52. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.003 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 3.85 Earth radii, with its error up to 4.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 65 times in a row. It is left alone for 14 more minutes | a duty of whoever publishes |

**EPIC 246061904.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 19 transits of which at least half was watched, 13 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 15.0 times, with the measured noise; 23.1 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 23.0 per cent of searches, from 24 orbits (6 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.13, permutation p 0.18 over 2000 shuffles, 29 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | 2 neighbours excluded, 3 not, 0 could not be tested; the odds count those that are left, and give them 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | not measured. That is told and does not decide: the odds count every neighbour | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.074 to 2.7 g/cm3, and this one has 2.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0061 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 3.2e-59. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0064 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.95 Earth radii, with its error up to 2.1 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 65 times in a row. It is left alone for 14 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 246061904.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Period of EPIC 246061904.91: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-246061904_TIC-404225518.json](EPIC-246061904_TIC-404225518.json): machine-readable summary
- [EPIC-246061904.01_transit_folded_light.csv](EPIC-246061904.01_transit_folded_light.csv): the numbers that the folded light in EPIC-246061904.01_transit.svg is drawn with
- [EPIC-246061904.91_transit_folded_light.csv](EPIC-246061904.91_transit_folded_light.csv): the numbers that the folded light in EPIC-246061904.91_transit.svg is drawn with
- [EPIC-246061904.01_folded-light.csv](EPIC-246061904.01_folded-light.csv), [EPIC-246061904.01_transits.csv](EPIC-246061904.01_transits.csv): folded light curve and individual transits
- [EPIC-246061904.91_folded-light.csv](EPIC-246061904.91_folded-light.csv), [EPIC-246061904.91_transits.csv](EPIC-246061904.91_transits.csv): folded light curve and individual transits
- [EPIC-246061904_TIC-404225518_light-curve-files.csv](EPIC-246061904_TIC-404225518_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
