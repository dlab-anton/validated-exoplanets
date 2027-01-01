# Rules and full measurements: EPIC 210736056

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 210736056.91 |
|---|---|
| Period (days) | 9.9496 ± 0.0020 |
| Middle of a transit (BJD, TDB) | 2457068.9771 ± 0.0078 |
| Length of the transit (hours) | 1.74 +0.18 −0.28 |
| Depth (parts per million) | 1644 ± 291 |
| Radius (Earth radii) | 1.33 +0.17 −0.14 |
| Size of the orbit (AU) | 0.0610 ± 0.0011 |
| Equilibrium temperature, no reflection (K) | 367.1 ± 6.0 |
| Transits measured | 6 |
| Public TRICERATOPS alone (FPP) | FPP 6.4 %, NFPP below 0.0001 %; without 3 pixel-excluded neighbours FPP 6.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.1 % |
| With all additions (FPP) | 1.4 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

EPIC 210736056: 0.324 ± 0.014 solar radii, 0.305 ± 0.016 solar masses, 3301 ± 81 K, 142.48 ± 0.81 parsecs away, TESS magnitude 15.07, right ascension 54.39769, declination 18.89645 degrees (epoch 2000).

Names of this star: EPIC 210736056, TIC 113953280, Gaia DR3 and DR4 56950239849717248, 2MASS J03373544+1853472, WISE J033735.46+185346.7, Gaia DR2 56950239849717248, UCAC4 545-007339. Also written: EPIC-210736056, EPIC210736056, TIC-113953280, TIC113953280.

Names of the planet: EPIC 210736056.91, TIC 113953280.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.4 % | the same |
| with larger errors of the light curve | 1.6 % | **candidate** |
| with a heavier star | 1.7 % | **candidate** |
| with a lighter star | 1.1 % | the same |
| with circular orbits | 1.1 % | the same |
| with half the background stars | 1.4 % | the same |
| with twice the background stars | 1.6 % | **candidate** |
| with the colours that TRICERATOPS itself uses | 1.4 % | the same |
| with heavier star and larger errors together | 1.8 % | **candidate** |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 210736056.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 7 transits of which at least half was watched, 6 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 7.8 times, with the measured noise; 9.5 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.9 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 22.6 per cent of searches, from 8 orbits (6 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.24, permutation p 0.83 over 2000 shuffles, 25 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.9e-05, from 7 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 56950239849716992, 24.1 arcsec away, with 1.9e-05; it would need an eclipse of 47.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.9e-05, from 7 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 56950239849716992, 24.1 arcsec away, with 1.9e-05; it would need an eclipse of 47.4 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.3 to 79 g/cm3, and this one has 13 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.014 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0027 that the period is another one. The equation alone says 8.1e-05. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.015 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 1.33 Earth radii, with its error up to 1.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 70 times in a row. It is left alone for 2 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 210736056.91: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-210736056_TIC-113953280.json](EPIC-210736056_TIC-113953280.json): machine-readable summary
- [EPIC-210736056.91_transit_folded_light.csv](EPIC-210736056.91_transit_folded_light.csv): the numbers that the folded light in EPIC-210736056.91_transit.svg is drawn with
- [EPIC-210736056.91_folded-light.csv](EPIC-210736056.91_folded-light.csv), [EPIC-210736056.91_transits.csv](EPIC-210736056.91_transits.csv): folded light curve and individual transits
- [EPIC-210736056_TIC-113953280_light-curve-files.csv](EPIC-210736056_TIC-113953280_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
