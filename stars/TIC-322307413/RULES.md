# Rules and full measurements: TIC 322307413

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 322307413.91 | TIC 322307413.92 |
|---|---|---|
| Period (days) | 13.622839 +0.000055 −0.000040 | 3.225743 +0.000013 −0.000010 |
| Middle of a transit (BJD, TDB) | 2458332.7710 +0.0051 −0.0064 | 2458326.8330 ± 0.0052 |
| Length of the transit (hours) | 3.76 ± 0.17 | 2.75 ± 0.21 |
| Depth (parts per million) | 882 ± 75 | 405 ± 43 |
| Radius (Earth radii) | 2.39 ± 0.13 | 1.65 +0.21 −0.14 |
| Size of the orbit (AU) | 0.1041 ± 0.0028 | 0.0403 ± 0.0011 |
| Equilibrium temperature, no reflection (K) | 671 ± 13 | 1080 ± 22 |
| Transits measured | 13 | 57 |
| Public TRICERATOPS alone (FPP) | FPP 5.3 %, NFPP 2.7 %; without 26 pixel-excluded neighbours FPP 2.6 %, NFPP below 0.0001 % | FPP 8.9 %, NFPP 3.2 %; without 26 pixel-excluded neighbours FPP 5.9 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.81 % | 1.9 % |
| With all additions (FPP) | 0.41 % | 0.98 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TIC 322307413: 0.788 ± 0.036 solar radii, 0.837 ± 0.072 solar masses, 5063 ± 121 K, 155.75 ± 0.25 parsecs away, TESS magnitude 11.27, right ascension 14.98524, declination -58.58806 degrees (epoch 2000.0).

Names of this star: TIC 322307413, Gaia DR3 and DR4 4904298841768986112, 2MASS J00595644-5835169, WISE J005956.42-583517.3, TYC 8479-01014-1, TYC 8479-1014-1, APASS 27147501, Gaia DR2 4904298841768986112, UCAC4 158-000893. Also written: TIC-322307413, TIC322307413.

Names of the planets: TIC 322307413.91; TIC 322307413.92.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 42 % | **candidate** |
| without what others wrote | 0.41 % | the same |
| with larger errors of the light curve | 0.42 % | the same |
| with a heavier star | 0.53 % | the same |
| with a lighter star | 0.34 % | the same |
| with circular orbits | 0.33 % | the same |
| with half the background stars | 0.41 % | the same |
| with twice the background stars | 0.42 % | the same |
| with heavier star and twice the background stars together | 0.54 % | the same |
| without any one of the 24 rules | | the same |

**Signal 92: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 60 % | **candidate** |
| without what others wrote | 0.98 % | the same |
| with larger errors of the light curve | 1 % | the same |
| with a heavier star | 1.4 % | the same |
| with a lighter star | 0.66 % | the same |
| with circular orbits | 1.2 % | the same |
| with half the background stars | 0.96 % | the same |
| with twice the background stars | 1.1 % | the same |
| with heavier star and circular orbits together | 2.6 % | **candidate** |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 322307413.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 14 transits of which at least half was watched, 13 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.7 times, with the measured noise; 17.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 6 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 12.0 minutes later than halfway between the odd ones, 1.7 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 43.5 per cent of searches, from 22 orbits (15 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.06, permutation p 0.33 over 2000 shuffles, 33 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2.8e-12, from 6 sectors. The likeliest other one is 4904298777345666048, 52.2 arcsec away, with 2.8e-12; it would need an eclipse of 1.62 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2.8e-12, from 6 sectors. The likeliest other one is 4904298777345666048, 52.2 arcsec away, with 2.8e-12; it would need an eclipse of 1.62 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.034 to 2.5 g/cm3, and this one has 2.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0041 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00044 that the period is another one. The equation alone says 1.6e-22. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0043 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.39 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TIC 322307413.92: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 63 transits of which at least half was watched, 57 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.1 times, with the measured noise; 14.1 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes later than halfway between the odd ones, 1.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 48.1 per cent of searches, from 76 orbits (63 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.03, permutation p 0.51 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 3.1e-12, from 6 sectors. The likeliest other one is 4904298777345666048, 52.2 arcsec away, with 3.1e-12; it would need an eclipse of 0.755 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 3.1e-12, from 6 sectors. The likeliest other one is 4904298777345666048, 52.2 arcsec away, with 3.1e-12; it would need an eclipse of 0.755 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.032 to 1.9 g/cm3, and this one has 2.4. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0098 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00059 that the period is another one. The equation alone says 9.4e-16. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.65 Earth radii, with its error up to 1.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 322307413.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 322307413.92: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-322307413.json](TIC-322307413.json): machine-readable summary
- [TIC-322307413.91_transit_folded_light.csv](TIC-322307413.91_transit_folded_light.csv): the numbers that the folded light in TIC-322307413.91_transit.svg is drawn with
- [TIC-322307413.92_transit_folded_light.csv](TIC-322307413.92_transit_folded_light.csv): the numbers that the folded light in TIC-322307413.92_transit.svg is drawn with
- [TIC-322307413.91_folded-light.csv](TIC-322307413.91_folded-light.csv), [TIC-322307413.91_transits.csv](TIC-322307413.91_transits.csv): folded light curve and individual transits
- [TIC-322307413.92_folded-light.csv](TIC-322307413.92_folded-light.csv), [TIC-322307413.92_transits.csv](TIC-322307413.92_transits.csv): folded light curve and individual transits
- [TIC-322307413_light-curve-files.csv](TIC-322307413_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
