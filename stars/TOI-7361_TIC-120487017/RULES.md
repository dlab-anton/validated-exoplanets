# Rules and full measurements: TOI-7361

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7361.01 |
|---|---|
| Period (days) | 8.215906 ± 0.000041 |
| Middle of a transit (BJD, TDB) | 2458744.4127 ± 0.0065 |
| Length of the transit (hours) | 3.80 ± 0.14 |
| Depth (parts per million) | 1229 ± 124 |
| Radius (Earth radii) | 3.73 ± 0.23 |
| Size of the orbit (AU) | 0.0812 ± 0.0021 |
| Equilibrium temperature, no reflection (K) | 1011 ± 23 |
| Transits measured | 9 |
| Public TRICERATOPS alone (FPP) | FPP 1.6 %, NFPP 0.34 %; without 130 pixel-excluded neighbours FPP 1.2 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 1.2 % |
| With all additions (FPP) | 1.1 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7361: 1.029 ± 0.046 solar radii, 1.078 ± 0.089 solar masses, 5889 ± 150 K, 299.06 ± 0.96 parsecs away, TESS magnitude 11.67, right ascension 337.22727, declination 39.46384 degrees (epoch 2000).

Names of this star: TOI-7361, TIC 120487017, Gaia DR3 and DR4 1909048504204928000, 2MASS J22285455+3927499, WISE J222854.52+392749.5, TYC 3204-02683-1, TYC 3204-2683-1, APASS 50920205, Gaia DR2 1909048504204928000, SDSS DR9 1237672766043652698, UCAC4 648-114341. Also written: TOI7361, TIC-120487017, TIC120487017.

Names of the planet: TOI-7361.01, TIC 120487017.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.1 % | the same |
| without any one of the 24 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7361.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 9 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 10.6 times, with the measured noise; 14.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 3 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.2 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| the times of odd and even transits fit one period | holds | the even ones come 14.0 minutes earlier than halfway between the odd ones, 2.1 sigma | shown, does not decide |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 27.7 per cent of searches, from 10 orbits (9 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.28, permutation p 0.036 over 2000 shuffles, 35 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 5.6e-05, from 1 sectors. The likeliest other one is 1909048504204957184, 22.2 arcsec away, with 3.4e-05; it would need an eclipse of 83.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 5.6e-05, from 1 sectors. The likeliest other one is 1909048504204957184, 22.2 arcsec away, with 3.4e-05; it would need an eclipse of 83.6 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.028 to 1.5 g/cm3, and this one has 1.4 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.011 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.00096 that the period is another one. The equation alone says 1.6e-17. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 3.73 Earth radii, with its error up to 4.0 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.04 in Gaia DR4, the newest and longest data, which decides. The older DR3 gave 1.48, above the limit of 1.4. There is no other sign in the measurements available | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, DataCite, Semantic Scholar, ESO and Gemini did not answer on 29 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 68 times in a row. It is left alone for 3 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7361.01: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7361_TIC-120487017.json](TOI-7361_TIC-120487017.json): machine-readable summary
- [TOI-7361.01_transit_folded_light.csv](TOI-7361.01_transit_folded_light.csv): the numbers that the folded light in TOI-7361.01_transit.svg is drawn with
- [TOI-7361.01_folded-light.csv](TOI-7361.01_folded-light.csv), [TOI-7361.01_transits.csv](TOI-7361.01_transits.csv): folded light curve and individual transits
- [TOI-7361_TIC-120487017_light-curve-files.csv](TOI-7361_TIC-120487017_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
