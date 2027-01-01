# Rules and full measurements: TOI-3398

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-3398.01 |
|---|---|
| Period (days) | 6.2106464 ± 0.0000092 |
| Middle of a transit (BJD, TDB) | 2458521.7420 ± 0.0023 |
| Length of the transit (hours) | 3.01 +0.11 −0.09 |
| Depth (parts per million) | 3378 ± 132 |
| Radius (Earth radii) | 4.01 ± 0.32 |
| Size of the orbit (AU) | 0.0596 ± 0.0014 |
| Equilibrium temperature, no reflection (K) | 753 ± 14 |
| Transits measured | 18 |
| Public TRICERATOPS alone (FPP) | FPP 0.83 %, NFPP below 0.0001 %; without 39 pixel-excluded neighbours FPP 0.83 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.26 % |
| With all additions (FPP) | 0.15 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-3398: 0.677 ± 0.037 solar radii, 0.734 ± 0.056 solar masses, 4636 ± 122 K, 165.90 ± 0.33 parsecs away, TESS magnitude 12.19, right ascension 143.54070, declination -7.43319 degrees (epoch 2000).

Names of this star: TOI-3398, TIC 46999289, Gaia DR3 and DR4 5742069428746130688, 2MASS J09340976-0725593, WISE J093409.79-072600.1, APASS 3799303, Gaia DR2 5742069428746130688, UCAC4 413-051184. Also written: TOI3398, TIC-46999289, TIC46999289.

Names of the planet: TOI-3398.01, TIC 46999289.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without the place of the lost light | 0.078 % | the same |
| without what others wrote | 0.15 % | the same |
| with larger errors of the light curve | 0.11 % | the same |
| with a heavier star | 0.086 % | the same |
| with a lighter star | 0.079 % | the same |
| with circular orbits | 71 % | **candidate** |
| with half the background stars | 0.072 % | the same |
| with twice the background stars | 0.083 % | the same |
| with circular orbits and larger errors together | 13 % | **candidate** |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-3398.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 19 transits of which at least half was watched, 18 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 28.8 times, with the measured noise; 40.3 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 5 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.4 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 3.2 minutes later than halfway between the odd ones, 1.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 22.0 per cent of searches, from 18 orbits (17 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.28, permutation p 0.95 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9985, all other stars together 0.0015, from 5 sectors. The likeliest other one is 5742069424451711104, 6.0 arcsec away, with 0.0015; it would need an eclipse of 44 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9985, all other stars together 0.0015, from 5 sectors. The likeliest other one is 5742069424451711104, 6.0 arcsec away, with 0.0015; it would need an eclipse of 44 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.42 to 2.6 g/cm3, and this one has 3.3. An orbit that is no circle can explain that | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0015 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00011 that the period is another one. The equation alone says 3.8e-78. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0019 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.01 Earth radii, with its error up to 4.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00. El-Badry et al. (2021) list another star, 6 arcseconds away, that moves with this one. Gaia sees it as a star of its own, so it is not the unseen companion that this rule asks about. There is nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.98304 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 68 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-3398.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-3398_TIC-46999289.json](TOI-3398_TIC-46999289.json): machine-readable summary
- [TOI-3398.01_transit_folded_light.csv](TOI-3398.01_transit_folded_light.csv): the numbers that the folded light in TOI-3398.01_transit.svg is drawn with
- [TOI-3398.01_folded-light.csv](TOI-3398.01_folded-light.csv), [TOI-3398.01_transits.csv](TOI-3398.01_transits.csv): folded light curve and individual transits
- [TOI-3398_TIC-46999289_light-curve-files.csv](TOI-3398_TIC-46999289_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: gave data.json back the pixel files that it had lost; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
