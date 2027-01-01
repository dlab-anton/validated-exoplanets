# Rules and full measurements: EPIC 248740571

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | EPIC 248740571.01 |
|---|---|
| Period (days) | 9.03226 ± 0.00083 |
| Middle of a transit (BJD, TDB) | 2457913.1099 ± 0.0031 |
| Length of the transit (hours) | 2.95 ± 0.10 |
| Depth (parts per million) | 1025 ± 56 |
| Radius (Earth radii) | 2.31 +0.15 −0.11 |
| Size of the orbit (AU) | 0.0787 ± 0.0018 |
| Equilibrium temperature, no reflection (K) | 735 ± 13 |
| Transits measured | 5 |
| Public TRICERATOPS alone (FPP) | FPP 2.2 %, NFPP below 0.0001 %; without 4 pixel-excluded neighbours FPP 2.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.98 % |
| With all additions (FPP) | 0.66 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

EPIC 248740571: 0.738 ± 0.035 solar radii, 0.796 ± 0.057 solar masses, 4980 ± 108 K, 452.7 ± 3.9 parsecs away, TESS magnitude 13.88, right ascension 158.86121, declination 9.25376 degrees (epoch 2000).

Names of this star: EPIC 248740571, TIC 392848730, Gaia DR3 and DR4 3869843500237682688, 2MASS J10352669+0915133, WISE J103526.67+091513.7, APASS 40041636, Gaia DR2 3869843500237682688, UCAC4 497-055337. Also written: EPIC-248740571, EPIC248740571, TIC-392848730, TIC392848730.

Names of the planet: EPIC 248740571.01, TIC 392848730.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.66 % | the same |
| with larger errors of the light curve | 0.73 % | the same |
| with a heavier star | 0.8 % | the same |
| with a lighter star | 0.64 % | the same |
| with circular orbits | 0.61 % | the same |
| with half the background stars | 0.67 % | the same |
| with twice the background stars | 0.68 % | the same |
| with the colours that TRICERATOPS itself uses | 0.73 % | the same |
| with heavier star and larger errors together | 0.86 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**EPIC 248740571.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits of which at least half was watched, 5 of them well enough to be measured alone | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| the signal is at least 7 times the noise | holds | 18.0 times, with the measured noise; 23.6 times with the formal error, as the limit is meant | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.3 |
| there is a dip wherever one should be | holds | the dips are too weak to look at them in parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.6 sigma apart | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.5 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes earlier than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 37.1 per cent of searches, from 9 orbits (3 orbits at its phase) | [Zink et al. 2021](https://doi.org/10.3847/1538-3881/ac2309), section 3.4.7 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.10, permutation p 0.22 over 2000 shuffles, 41 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.998, all other stars together 0.002, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 3869843495944289280, 8.4 arcsec away, with 0.0019; it would need an eclipse of 37.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.998, all other stars together 0.002, from 4 dips in 1 campaigns of K2, in patches of the pixels corrected for the roll. The likeliest other one is 3869843495944289280, 8.4 arcsec away, with 0.0019; it would need an eclipse of 37.1 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.26 to 3.8 g/cm3, and this one has 2.8 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0066 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00026 that the period is another one. The equation alone says 9.5e-28. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.007 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 1765 s. With Kepler and K2, planets were validated at this pace | [delSer et al. 2022](https://doi.org/10.1093/mnras/stac3087), sections 2 and 4 |
| it is smaller than 8 Earth radii | holds | 2.31 Earth radii, with its error up to 2.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.02, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 76 times in a row. It is left alone for 3 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of EPIC 248740571.01: covered by exam 3 (K2) (29 December 2026). Planets were planted into the real light of 2,788 stars, and nobody knew the truth before the programs were frozen. Of 1693 periods that passed, 1 was wrong (at most 0.33 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [EPIC-248740571_TIC-392848730.json](EPIC-248740571_TIC-392848730.json): machine-readable summary
- [EPIC-248740571.01_transit_folded_light.csv](EPIC-248740571.01_transit_folded_light.csv): the numbers that the folded light in EPIC-248740571.01_transit.svg is drawn with
- [EPIC-248740571.01_folded-light.csv](EPIC-248740571.01_folded-light.csv), [EPIC-248740571.01_transits.csv](EPIC-248740571.01_transits.csv): folded light curve and individual transits
- [EPIC-248740571_TIC-392848730_light-curve-files.csv](EPIC-248740571_TIC-392848730_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
