# Rules and full measurements: TOI-5493

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-5493.91 |
|---|---|
| Period (days) | 1.952594 ± 0.000010 |
| Middle of a transit (BJD, TDB) | 2458493.4169 ± 0.0062 |
| Length of the transit (hours) | 2.17 ± 0.11 |
| Depth (parts per million) | 206 ± 29 |
| Radius (Earth radii) | 1.50 ± 0.12 |
| Size of the orbit (AU) | 0.03198 ± 0.00082 |
| Equilibrium temperature, no reflection (K) | 1683 ± 30 |
| Transits measured | 78 |
| Public TRICERATOPS alone (FPP) | FPP 7.3 %, NFPP 0.012 %; without 39 pixel-excluded neighbours FPP 7.3 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 2.8 % |
| With all additions (FPP) | 1.2 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-5493: 1.017 ± 0.048 solar radii, 1.150 ± 0.095 solar masses, 6188 ± 143 K, 221.17 ± 0.66 parsecs away, TESS magnitude 10.74, right ascension 128.64027, declination 9.03534 degrees (epoch 2000).

Names of this star: TOI-5493, EPIC 211265282, TIC 468979441, Gaia DR3 and DR4 599682785775732480, 2MASS J08343365+0902073, WISE J083433.64+090207.3, TYC 0797-00359-1, TYC 797-359-1, APASS 38451030, Gaia DR2 599682785775732480, UCAC4 496-051975. Also written: TOI5493, EPIC-211265282, EPIC211265282, TIC-468979441, TIC468979441.

Names of the planet: TOI-5493.91, EPIC 211265282.91, TIC 468979441.91.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 91: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 1.2 % | the same |
| without any one of the 22 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-5493.91: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 85 transits of which at least half was watched, 78 of them well enough to be measured alone | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 7.8 times, with the measured noise; 9.8 times with the formal error, as the limit is meant; nobody else has listed this signal, so it needs them with the measured noise | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 2 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 1.1 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 25.6 per cent of searches, from 96 orbits (81 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no neighbour can be the source | holds | ON TARGET: the target 0.9999, all other stars together 9e-05, from 8 sectors. The likeliest other one is 599682712760589568, 52.5 arcsec away, with 8.9e-05; it would need an eclipse of 28.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | ON TARGET: the target 0.9999, all other stars together 9e-05, from 8 sectors. The likeliest other one is 599682712760589568, 52.5 arcsec away, with 8.9e-05; it would need an eclipse of 28.9 per cent | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.051 to 2.2 g/cm3, and this one has 1.5 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.012 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 0.0018 that the period is another one. The equation alone says 1.8e-06. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 0 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 200 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 1.50 Earth radii, with its error up to 1.6 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 1.00, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source said so in the search before first publication on 2026-12-03 (10.5281/zenodo.24969501) | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no conflicting refereed odds in the search before first publication on 2026-12-03 (10.5281/zenodo.24969501) | a duty of whoever publishes |
| the search for earlier work was complete | holds | earlier work was searched across 12 sources before the first publication on 2026-12-03 (10.5281/zenodo.24969501) | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes, all that are needed. Without an answer so far: dust_3d: argonaut.skymaps.info: timeout, 11 times in a row. It is left alone for 5 more minutes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-5493.91: covered by exam 3 (TESS) (29 December 2026). Planets were planted into the real light of 2,197 stars, and nobody knew the truth before the programs were frozen. Of 941 periods that passed, 0 were wrong (at most 0.39 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-5493_TIC-468979441.json](TOI-5493_TIC-468979441.json): machine-readable summary
- [TOI-5493.91_folded-light.csv](TOI-5493.91_folded-light.csv), [TOI-5493.91_transits.csv](TOI-5493.91_transits.csv): folded light curve and individual transits
- [TOI-5493_TIC-468979441_light-curve-files.csv](TOI-5493_TIC-468979441_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/33e14eeeccda/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
