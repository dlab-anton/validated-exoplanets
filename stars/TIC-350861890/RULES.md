# Rules and full measurements: TIC 350861890

Back to summary: [README.md](README.md). I did not measure planet masses. Statistical validation is not dynamical confirmation.

## Full measurements

| | TIC 350861890.91 | TIC 350861890.92 |
|---|---|---|
| Period (days) | 16.569850 +0.000038 −0.000054 | 9.095255 ± 0.000046 |
| Middle of a transit (BJD, TDB) | 2458336.3151 ± 0.0034 | 2458329.8133 ± 0.0089 |
| Length of the transit (hours) | 3.95 +0.11 −0.09 | 3.26 ± 0.17 |
| Depth (parts per million) | 800 ± 44 | 258 ± 33 |
| Radius (Earth radii) | 2.34 ± 0.12 | 1.33 ± 0.10 |
| Size of the orbit (AU) | 0.1211 ± 0.0028 | 0.0810 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 655 ± 12 | 801 ± 15 |
| Transits measured | 49 | 101 |
| Public TRICERATOPS alone (FPP) | FPP 2.3 %, NFPP 0.19 %; without 56 pixel-excluded neighbours FPP 2.1 %, NFPP below 0.0001 % | FPP 7 %, NFPP 0.85 %; without 56 pixel-excluded neighbours FPP 6.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.71 % | 2.4 % |
| With all additions (FPP) | 0.37 % | 1.3 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % | below 0.0001 % |
| The rules say | validated | validated |

## The star

TIC 350861890: 0.820 ± 0.039 solar radii, 0.863 ± 0.063 solar masses, 5224 ± 136 K, 197.43 ± 0.40 parsecs away, TESS magnitude 11.57, right ascension 90.50619, declination -58.02778 degrees (epoch 2000.0).

Names of this star: TIC 350861890, Gaia DR3 and DR4 5495613072747467392, 2MASS J06020148-5801400, WISE J060201.51-580140.0, TYC 8529-00805-1, TYC 8529-805-1, AP J06020148-5801400, APASS 27277321, GALAH 171227004601362, Gaia DR2 5495613072747467392, UCAC4 160-006885. Also written: TIC-350861890, TIC350861890.

Names of the planets: TIC 350861890.91; TIC 350861890.92.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 5 % | **candidate** |
| without what others wrote | 0.37 % | the same |
| with larger errors of the light curve | 0.39 % | the same |
| with a heavier star | 0.41 % | the same |
| with a lighter star | 0.35 % | the same |
| with circular orbits | 0.31 % | the same |
| with half the background stars | 0.35 % | the same |
| with twice the background stars | 0.35 % | the same |
| with heavier star and larger errors together | 0.44 % | the same |
| without any one of the 24 rules | | the same |

**Signal 92: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 62 % | **candidate** |
| without what others wrote | 1.3 % | the same |
| with larger errors of the light curve | 1.4 % | the same |
| with a heavier star | 1.6 % | **candidate** |
| with a lighter star | 0.98 % | the same |
| with circular orbits | 0.87 % | the same |
| with half the background stars | 1.2 % | the same |
| with twice the background stars | 1.4 % | the same |
| with heavier star and twice the background stars together | 1.8 % | **candidate** |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TIC 350861890.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 54 transits of which at least half was watched, 49 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 19.3 times, with the measured noise; 26.0 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 16 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.6 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 50.5 per cent of searches, from 82 orbits (52 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.25, permutation p 0.91 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9997, all other stars together 0.00027, from 22 sectors. The likeliest other one is 5495613824367906560, 16.6 arcsec away, with 0.00012; it would need an eclipse of 10.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9997, all other stars together 0.00027, from 22 sectors. The likeliest other one is 5495613824367906560, 16.6 arcsec away, with 0.00012; it would need an eclipse of 10.3 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.16 to 2.7 g/cm3, and this one has 2.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0037 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00019 that the period is another one. The equation alone says 7.6e-68. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.004 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 2.34 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

**TIC 350861890.92: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 104 transits of which at least half was watched, 101 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 8.4 times, with the measured noise; 11.4 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.7 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 16.0 minutes earlier than halfway between the odd ones, 1.7 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 52.5 per cent of searches, from 136 orbits (99 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.12, permutation p 0.2 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9994, all other stars together 0.0006, from 31 sectors. The likeliest other one is 5495613824367906560, 16.6 arcsec away, with 0.00019; it would need an eclipse of 3.31 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9994, all other stars together 0.0006, from 31 sectors. The likeliest other one is 5495613824367906560, 16.6 arcsec away, with 0.00019; it would need an eclipse of 3.31 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.028 to 3.1 g/cm3, and this one has 2.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0018 that the period is another one. The equation alone says 4.8e-08. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.33 Earth radii, with its error up to 1.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TIC 350861890.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Period of TIC 350861890.92: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TIC-350861890.json](TIC-350861890.json): machine-readable summary
- [TIC-350861890.91_transit_folded_light.csv](TIC-350861890.91_transit_folded_light.csv): the numbers that the folded light in TIC-350861890.91_transit.svg is drawn with
- [TIC-350861890.92_transit_folded_light.csv](TIC-350861890.92_transit_folded_light.csv): the numbers that the folded light in TIC-350861890.92_transit.svg is drawn with
- [TIC-350861890.91_folded-light.csv](TIC-350861890.91_folded-light.csv), [TIC-350861890.91_transits.csv](TIC-350861890.91_transits.csv): folded light curve and individual transits
- [TIC-350861890.92_folded-light.csv](TIC-350861890.92_folded-light.csv), [TIC-350861890.92_transits.csv](TIC-350861890.92_transits.csv): folded light curve and individual transits
- [TIC-350861890_light-curve-files.csv](TIC-350861890_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
