# Rules and full measurements: TOI-4156

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-4156.91 |
|---|---|
| Period (days) | 1.1773308 +0.0000056 −0.0000040 |
| Middle of a transit (BJD, TDB) | 2458684.2604 +0.0037 −0.0055 |
| Length of the transit (hours) | 1.88 +0.12 −0.10 |
| Depth (parts per million) | 130 ± 16 |
| Radius (Earth radii) | 1.230 ± 0.092 |
| Size of the orbit (AU) | 0.02262 ± 0.00058 |
| Equilibrium temperature, no reflection (K) | 1982 ± 36 |
| Transits measured | 298 |
| Public TRICERATOPS alone (FPP) | FPP 6.7 %, NFPP 0.28 %; without 33 pixel-excluded neighbours FPP 6.4 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.4 % |
| With all additions (FPP) | 1.1 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-4156: 1.060 ± 0.049 solar radii, 1.112 ± 0.091 solar masses, 6001 ± 138 K, 214.27 ± 0.47 parsecs away, TESS magnitude 10.72, right ascension 230.78140, declination 76.33173 degrees (epoch 2000).

Names of this star: TOI-4156, TIC 462553953, Gaia DR3 and DR4 1701162092688377984, 2MASS J15230753+7619542, WISE J152307.44+761954.6, TYC 4560-02722-1, TYC 4560-2722-1, APASS 60591289, Gaia DR2 1701162092688377984, UCAC4 832-014139. Also written: TOI4156, TIC-462553953, TIC462553953.

Names of the planet: TOI-4156.91, TIC 462553953.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.1 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-4156.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 323 transits of which at least half was watched, 298 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 9.0 times, with the measured noise; 11.4 times with the formal error, as the limit is meant; my record takes this signal from my own search and not from someone else's list, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 2.0 minutes later than halfway between the odd ones, 0.3 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 93.1 per cent of searches, from 346 orbits (300 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.28, permutation p 0.03 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9995, all other stars together 0.00053, from 18 sectors. The likeliest other one is 1701162088392711168, 15.6 arcsec away, with 0.00051; it would need an eclipse of 10.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9995, all other stars together 0.00053, from 18 sectors. The likeliest other one is 1701162088392711168, 15.6 arcsec away, with 0.00051; it would need an eclipse of 10.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.046 to 2.1 g/cm3, and this one has 1.3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00099 that the period is another one. The equation alone says 4.5e-11. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 600 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.23 Earth radii, with its error up to 1.3 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.93, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-09 (10.5281/zenodo.25034353) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-09 (10.5281/zenodo.25034353) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 16 sources before the first publication on 2026-12-09 (10.5281/zenodo.25034353) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 11 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-4156.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-4156_TIC-462553953.json](TOI-4156_TIC-462553953.json): machine-readable summary
- [TOI-4156.91_transit_folded_light.csv](TOI-4156.91_transit_folded_light.csv): the numbers that the folded light in TOI-4156.91_transit.svg is drawn with
- [TOI-4156.91_folded-light.csv](TOI-4156.91_folded-light.csv), [TOI-4156.91_transits.csv](TOI-4156.91_transits.csv): folded light curve and individual transits
- [TOI-4156_TIC-462553953_light-curve-files.csv](TOI-4156_TIC-462553953_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
