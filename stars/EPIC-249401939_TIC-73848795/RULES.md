# Rules and full measurements: EPIC 249401939

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 249401939.01 |
|---|---|
| Period (days) | 18.7855 ± 0.0011 |
| Middle of a transit (BJD, TDB) | 2458005.0825 ± 0.0022 |
| Length of the transit (hours) | 3.567 ± 0.086 |
| Depth (parts per million) | 1141 ± 40 |
| Radius (Earth radii) | 2.73 ± 0.18 |
| Size of the orbit (AU) | 0.1307 ± 0.0031 |
| Equilibrium temperature, no reflection (K) | 617 ± 12 |
| Transits measured | 3 |
| Public TRICERATOPS alone (FPP) | FPP 18 %, NFPP 17 %; without 8 pixel-excluded neighbours FPP 1.6 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.91 % |
| With all additions (FPP) | 0.52 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

EPIC 249401939: 0.805 ± 0.038 solar radii, 0.838 ± 0.060 solar masses, 5158 ± 128 K, 297.2 ± 1.3 parsecs away, TESS magnitude 12.92, right ascension 233.05553, declination -23.02980 degrees (epoch 2000).

Names of this star: EPIC 249401939, TIC 73848795, Gaia DR3 and DR4 6239525975630346368, 2MASS J15321332-2301472, WISE J153213.33-230147.4, APASS 11404394, Gaia DR2 6239525975630346368, UCAC4 335-077993. Also written: EPIC-249401939, EPIC249401939, TIC-73848795, TIC73848795.

Names of the planet: EPIC 249401939.01, TIC 73848795.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.52 % | the same |
| with larger errors of the light curve | 0.54 % | the same |
| with a heavier star | 0.56 % | the same |
| with a lighter star | 0.48 % | the same |
| with circular orbits | 0.64 % | the same |
| with half the background stars | 0.53 % | the same |
| with twice the background stars | 0.58 % | the same |
| with the colours that TRICERATOPS itself uses | 0.51 % | the same |
| with circular orbits and twice the background stars together | 0.71 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 249401939.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits of which at least half was watched, 3 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 28.5 times, with the measured noise; 42.9 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 94.0 per cent of searches, from 5 orbits (3 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.09, permutation p 0.24 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 0.00011, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 6239525975630346240, 9.6 arcsec away, with 8.3e-05; it would need an eclipse of 0.304 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 0.00011, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 6239525975630346240, 9.6 arcsec away, with 8.3e-05; it would need an eclipse of 0.304 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.28 to 4.3 g/cm3, and this one has 2.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0052 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00011 that the period is another one. The equation alone says 3.5e-08. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0059 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.73 Earth radii, with its error up to 2.9 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.99. El-Badry et al. (2021) list another star, 10 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 64 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 249401939.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-249401939_TIC-73848795.json](EPIC-249401939_TIC-73848795.json): machine-readable summary
- [EPIC-249401939.01_transit_folded_light.csv](EPIC-249401939.01_transit_folded_light.csv): the numbers that the folded light in EPIC-249401939.01_transit.svg is drawn with
- [EPIC-249401939.01_folded-light.csv](EPIC-249401939.01_folded-light.csv), [EPIC-249401939.01_transits.csv](EPIC-249401939.01_transits.csv): folded light curve and individual transits
- [EPIC-249401939_TIC-73848795_light-curve-files.csv](EPIC-249401939_TIC-73848795_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
