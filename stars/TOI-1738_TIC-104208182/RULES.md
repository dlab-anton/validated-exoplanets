# Rules and full measurements: TOI-1738

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-1738.01 |
|---|---|
| Period (days) | 3.6985840 ± 0.0000049 |
| Middle of a transit (BJD, TDB) | 2458792.6578 +0.0016 −0.0022 |
| Length of the transit (hours) | 1.508 +0.055 −0.072 |
| Depth (parts per million) | 2988 ± 247 |
| Radius (Earth radii) | 4.04 ± 0.31 |
| Size of the orbit (AU) | 0.04047 ± 0.00069 |
| Equilibrium temperature, no reflection (K) | 799 ± 12 |
| Transits measured | 23 |
| Public TRICERATOPS alone (FPP) | FPP 2.1 %, NFPP 0.071 %; without 150 pixel-excluded neighbours FPP 2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.64 % |
| With all additions (FPP) | 0.32 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-1738: 0.673 ± 0.028 solar radii, 0.644 ± 0.033 solar masses, 4067 ± 98 K, 141.44 ± 0.27 parsecs away, TESS magnitude 12.49, right ascension 54.50198, declination 50.95549 degrees (epoch 2000).

Names of this star: TOI-1738, TIC 104208182, Gaia DR3 and DR4 442083492038286336, 2MASS J03380047+5057197, WISE J033800.50+505718.8, APASS 56550789, Gaia DR2 442083492038286336, UCAC4 705-026143. Also written: TOI1738, TIC-104208182, TIC104208182.

Names of the planet: TOI-1738.01, TIC 104208182.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.32 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-1738.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 23 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 13.8 times, with the measured noise; 18.5 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.3 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 1.8 minutes earlier than halfway between the odd ones, 0.4 sigma | shown, does not decide |
| no second eclipse in the orbit search or halfway between transits | holds | noise alone gives the strongest dip outside the transits in 10.7 per cent of searches, from 25 orbits (22 orbits at its phase). At phase 0.5 the dip in the transit-protected TESS SPOC light is 99.3 ± 169.8 ppm (0.58 formal sigma, 4.63 per cent of the primary box) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 -0.10, permutation p 0.64 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9996, all other stars together 0.0004, from 4 sectors. The likeliest other one is 442083492038347520, 21.5 arcsec away, with 0.00027; it would need an eclipse of 30.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9996, all other stars together 0.0004, from 4 sectors. The likeliest other one is 442083492038347520, 21.5 arcsec away, with 0.00027; it would need an eclipse of 30.5 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.84 to 22 g/cm3, and this one has 3 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.0032 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00047 that the period is another one. The equation alone says 6.4e-33. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.0035 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.04 Earth radii, with its error up to 4.4 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | others reckoned: Valizadegan et al. 2025 (J/AJ/170/287/table14) EScore 0.99037 (limit 0.5) | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar and Gemini did not answer on 30 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 72 times in a row. It is left alone for 1 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-1738.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-1738_TIC-104208182.json](TOI-1738_TIC-104208182.json): machine-readable summary
- [TOI-1738.01_transit_folded_light.csv](TOI-1738.01_transit_folded_light.csv): the numbers that the folded light in TOI-1738.01_transit.svg is drawn with
- [TOI-1738.01_folded-light.csv](TOI-1738.01_folded-light.csv), [TOI-1738.01_transits.csv](TOI-1738.01_transits.csv): folded light curve and individual transits
- [TOI-1738_TIC-104208182_light-curve-files.csv](TOI-1738_TIC-104208182_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: gave data.json back the pixel files that it had lost; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
