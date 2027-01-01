# Rules and full measurements: EPIC 212771557

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 212771557.01 |
|---|---|
| Period (days) | 8.4914 ± 0.0013 |
| Middle of a transit (BJD, TDB) | 2458182.4712 ± 0.0047 |
| Length of the transit (hours) | 2.83 ± 0.17 |
| Depth (parts per million) | 720 ± 65 |
| Radius (Earth radii) | 2.26 ± 0.19 |
| Size of the orbit (AU) | 0.0802 ± 0.0019 |
| Equilibrium temperature, no reflection (K) | 841 ± 16 |
| Transits measured | 7 |
| Public TRICERATOPS alone (FPP) | FPP 3.5 %, NFPP below 0.0001 %; without 2 pixel-excluded neighbours FPP 3.5 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.48 % |
| With all additions (FPP) | 0.97 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

EPIC 212771557: 0.845 ± 0.041 solar radii, 0.945 ± 0.070 solar masses, 5370 ± 122 K, 483.6 ± 3.8 parsecs away, TESS magnitude 13.42, right ascension 199.37775, declination -6.37157 degrees (epoch 2000).

Names of this star: EPIC 212771557, TIC 178920155, Gaia DR3 and DR4 3634508876152074624, 2MASS J13173065-0622176, WISE J131730.66-062217.8, APASS 3942874, Gaia DR2 3634508876152074624, UCAC4 419-056620. Also written: EPIC-212771557, EPIC212771557, TIC-178920155, TIC178920155.

Names of the planet: EPIC 212771557.01, TIC 178920155.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.97 % | the same |
| with larger errors of the light curve | 1.1 % | the same |
| with a heavier star | 0.98 % | the same |
| with a lighter star | 1.1 % | the same |
| with circular orbits | 0.88 % | the same |
| with half the background stars | 0.99 % | the same |
| with twice the background stars | 1 % | the same |
| with the colours that TRICERATOPS itself uses | 1.1 % | the same |
| with lighter star and larger errors together | 1.1 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 212771557.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 8 transits of which at least half was watched, 7 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 11.5 times, with the measured noise; 20.1 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.5 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 12.0 minutes later than halfway between the odd ones, 1.0 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 37.8 per cent of searches, from 8 orbits (4 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.17, permutation p 0.78 over 2000 shuffles, 31 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 1, all other stars together 1.4e-06, from 8 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 3634505783776203648, 132.0 arcsec away, with 1.4e-06; it would need an eclipse of 85.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 1, all other stars together 1.4e-06, from 8 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 3634505783776203648, 132.0 arcsec away, with 1.4e-06; it would need an eclipse of 85.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.13 to 4.6 g/cm3, and this one has 2.2 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0097 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00046 that the period is another one. The equation alone says 2.3e-14. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.01 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1766 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.26 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.97. El-Badry et al. (2021) list another star, 28 arcseconds away, that seems to move with this one; their measure of a chance pair is 0.18, and a likely pair has less than 0.1. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 71 times in a row. It is left alone for 9 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 212771557.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-212771557_TIC-178920155.json](EPIC-212771557_TIC-178920155.json): machine-readable summary
- [EPIC-212771557.01_transit_folded_light.csv](EPIC-212771557.01_transit_folded_light.csv): the numbers that the folded light in EPIC-212771557.01_transit.svg is drawn with
- [EPIC-212771557.01_folded-light.csv](EPIC-212771557.01_folded-light.csv), [EPIC-212771557.01_transits.csv](EPIC-212771557.01_transits.csv): folded light curve and individual transits
- [EPIC-212771557_TIC-178920155_light-curve-files.csv](EPIC-212771557_TIC-178920155_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
