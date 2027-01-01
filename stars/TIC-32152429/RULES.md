# Rules and full measurements: TIC 32152429

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 32152429.01 | TIC 32152429.91 |
|---|---|---|
| Period (days) | 3.7490786 ± 0.0000043 | 5.747492 ± 0.000016 |
| Middle of a transit (BJD, TDB) | 2458326.4156 ± 0.0020 | 2458330.0531 ± 0.0048 |
| Length of the transit (hours) | 2.228 ± 0.058 | 2.24 ± 0.10 |
| Depth (parts per million) | 1151 ± 60 | 779 ± 73 |
| Radius (Earth radii) | 2.75 ± 0.18 | 2.35 ± 0.18 |
| Size of the orbit (AU) | 0.04547 ± 0.00099 | 0.0604 ± 0.0014 |
| Equilibrium temperature, no reflection (K) | 1049 ± 18 | 910 ± 16 |
| Transits measured | 217 | 142 |
| Public TRICERATOPS alone (FPP) | FPP 2.5 %, NFPP 1.4 %; without 35 pixel-excluded neighbours FPP 1.2 %, NFPP below 0.0001 % | FPP 4.4 %, NFPP 1.6 %; without 35 pixel-excluded neighbours FPP 2.8 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.5 % | 1.3 % |
| With all additions (FPP) | 0.3 % | 0.69 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TIC 32152429: 0.811 ± 0.037 solar radii, 0.884 ± 0.064 solar masses, 5152 ± 117 K, 314.4 ± 1.1 parsecs away, TESS magnitude 12.77, right ascension 59.41440, declination -68.99662 degrees (epoch 2000).

Names of this star: TIC 32152429, Gaia DR3 and DR4 4666694280223655168, 2MASS J03573945-6859477, WISE J035739.50-685947.4, APASS 32010147, Gaia DR2 4666694280223655168, UCAC4 106-003349. Also written: TIC-32152429, TIC32152429.

Names of the planets: TIC 32152429.01; TIC 32152429.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.3 % | the same |
| without any one of the 24 rules | | the same |

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.69 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 32152429.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 231 transits of which at least half was watched, 217 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 20.5 times, with the measured noise; 26.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 18 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.7 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 10.4 per cent of searches, from 268 orbits (220 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.25, permutation p 0.048 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9998, all other stars together 0.00018, from 24 sectors. The likeliest other one is 4666694275927915264, 26.8 arcsec away, with 0.00013; it would need an eclipse of 23 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9998, all other stars together 0.00018, from 24 sectors. The likeliest other one is 4666694275927915264, 26.8 arcsec away, with 0.00013; it would need an eclipse of 23 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.32 to 3.5 g/cm3, and this one has 2.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.003 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00021 that the period is another one. The equation alone says 1e-98. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0032 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.75 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TIC 32152429.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 158 transits of which at least half was watched, 142 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 11.5 times, with the measured noise; 15.0 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 7 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 10.0 minutes earlier than halfway between the odd ones, 0.9 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 60.0 per cent of searches, from 184 orbits (147 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.09, permutation p 0.26 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 2e-05, from 24 sectors. The likeliest other one is 4666694275927915264, 26.8 arcsec away, with 1.4e-05; it would need an eclipse of 15.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 2e-05, from 24 sectors. The likeliest other one is 4666694275927915264, 26.8 arcsec away, with 1.4e-05; it would need an eclipse of 15.8 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.31 to 6 g/cm3, and this one has 2.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0069 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00055 that the period is another one. The equation alone says 1.5e-24. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0071 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.35 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.03, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 32152429.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 32152429.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-32152429.json](TIC-32152429.json): machine-readable summary
- [TIC-32152429.01_transit_folded_light.csv](TIC-32152429.01_transit_folded_light.csv): the numbers that the folded light in TIC-32152429.01_transit.svg is drawn with
- [TIC-32152429.91_transit_folded_light.csv](TIC-32152429.91_transit_folded_light.csv): the numbers that the folded light in TIC-32152429.91_transit.svg is drawn with
- [TIC-32152429.01_folded-light.csv](TIC-32152429.01_folded-light.csv), [TIC-32152429.01_transits.csv](TIC-32152429.01_transits.csv): folded light curve and individual transits
- [TIC-32152429.91_folded-light.csv](TIC-32152429.91_folded-light.csv), [TIC-32152429.91_transits.csv](TIC-32152429.91_transits.csv): folded light curve and individual transits
- [TIC-32152429_light-curve-files.csv](TIC-32152429_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
