# Rules and full measurements: TOI-7952

Back to summary: [README.md](README.md). I did not measure a mass. Statistical validation is not dynamical confirmation.

## Full measurements

| | TOI-7952.01 |
|---|---|
| Period (days) | 23.884346 ± 0.000018 |
| Middle of a transit (BJD, TDB) | 2458601.84484 ± 0.00094 |
| Length of the transit (hours) | 7.229 ± 0.044 |
| Depth (parts per million) | 656 ± 19 |
| Radius (Earth radii) | 4.27 ± 0.23 |
| Size of the orbit (AU) | 0.1778 ± 0.0044 |
| Equilibrium temperature, no reflection (K) | 911 ± 16 |
| Transits measured | 4 |
| Public TRICERATOPS alone (FPP) | FPP 0.05 %, NFPP below 0.0001 % |
| With Gaia published limits (FPP) | 0.0052 % |
| With all additions (FPP) | 0.013 % |
| Part of known neighbours in it (NFPP) | below 0.0001 % |
| The rules say | validated |

## The star

TOI-7952: 1.616 ± 0.076 solar radii, 1.30 ± 0.10 solar masses, 6267 ± 153 K, 33.915 ± 0.013 parsecs away, TESS magnitude 5.59, right ascension 219.79519, declination -46.58448 degrees (epoch 2000.0).

Names of this star: TOI-7952, HD 128582, HIP 71639, TIC 128703021, Gaia DR3 and DR4 6098070987224611840, 2MASS J14391085-4635039, WISE J143910.65-463506.1, TYC 8279-03080-1, TYC 8279-3080-1, LTT 5800, CD-46 9469, CPC 0 12505, CPD-46 6899, GC 19725, GCRV 8515, GEN# +1.00128582, Gaia DR2 6098070987224611840, HIC 71639, HR 5457, IRAS 14358-4622, NLTT 37969, PLX 3305, PLX 3305.00, PPM 319747, SAO 225089, SKY# 26637, TD1 17601, UBV 12760, UBV M 20273, UCAC4 218-089673, WEB 12347, [CS62] E6 41, [CS62] E6 A, uvby98 100128582. Also written: TOI7952, HD-128582, HD128582, HIP-71639, HIP71639, TIC-128703021, TIC128703021.

Names of the planet: TOI-7952.01, TIC 128703021.01.

## One piece switched off at a time

Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.

**Signal 01: validated**

| Without, or with | Chance of another cause | Verdict then |
|---|---|---|
| without what others wrote | 0.013 % | the same |
| without any one of the 23 rules | | the same |

## All rules

Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.

**TOI-7952.01: validated**

| Rule | Result | Why | Limit from |
|---|---|---|---|
| at least three transits were seen, or two that are alike | holds | 4 transits used | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the signal is at least 7 times the noise | holds | 36.7 times, with the measured noise; 115.1 times with the formal error, as the limit is meant | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.1 |
| there is a dip wherever one should be | holds | in all 4 parts | shown, does not decide |
| the answer of the programs explains all the light | holds | period and day are those that explain the light of the whole star best | a duty of whoever publishes |
| odd and even transits are equally deep | holds | 0.8 sigma apart | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.1 |
| no second eclipse | holds | noise alone gives the strongest dip outside the transits in 11.5 per cent of searches, from 5 orbits (4 orbits at its phase) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.2.2 |
| no waves beside the dip | holds | folded points outside the transit show no clear wave (within-wing lag-1 +0.21, permutation p 0.087 over 2000 shuffles, 34 points) | [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9), appendix A.3.1 and A.3.4 |
| no neighbour can be the source | holds | the place where the light is lost fits no catalogue star. The odds count every non-arithmetic neighbour without pixel weights, and give them 8e-92 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the lost light comes from the star | holds | not measured. That is told and does not decide: the odds count every neighbour | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the length of the transit fits this star | holds | it asks for a star of 0.21 to 0.59 g/cm3, and this one has 0.43 | shown, does not decide |
| the chance of another cause is below 0.015 | holds | 0.00013 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no other period: settled, and the chance is below 0.01 | holds | 7.5e-05 that the period is another one. The equation alone says 1.6e-05. The rest is what it cannot weigh: of 3087 periods that it settled for planted planets, 87 were wrong. A second program, blind on the same light, settles the same period | [Burke et al. 2019](https://doi.org/10.3847/1538-3881/aafb79), section 7 |
| that is sure, also at the upper end of its range | holds | upper end 0.00026 | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the part of known neighbours is below 0.001 | holds | 8e-92 with the neighbours' light counted right (the larger of the two; 8.7e-95 as TRICERATOPS prints it) | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| the data are fast enough for the method | holds | one measurement every 120 s | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), section 4.2 |
| it is smaller than 8 Earth radii | holds | 4.27 Earth radii, with its error up to 4.5 | [Giacalone et al. 2021](https://doi.org/10.3847/1538-3881/abc6af), on planets above 8 Earth radii |
| the star shows no sign of a companion | holds | RUWE 0.95, and nothing else in the saved rows | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| a sharp image shows no companion | holds | 0 images with a contrast curve. There is none, so the odds have to be low enough without | [Collier et al. 2026](https://doi.org/10.3847/1538-3881/aea4aa), section 4.7 |
| no observation contradicts it | holds | none does | a duty of whoever publishes |
| nobody has shown that it is a false alarm | holds | no source says so | a duty of whoever publishes |
| others' refereed odds agree, or the difference is explained | holds | no refereed paper gives odds for this signal | a duty of whoever publishes |
| the search for earlier work was complete | holds | every source that could hold a word on this planet answered. SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 28 December 2026. | a duty of whoever publishes |
| every archive that was asked about the star has answered | holds | yes | a duty of whoever publishes |

## How the programs were tested

- Period of TOI-7952.01: covered by exam 2 (28 December 2026). Planets were planted into the real light of 1,478 stars, and nobody knew the truth before the programs were frozen. Of 812 periods that passed, 1 was wrong (at most 0.68 % at 95 % confidence).
- Place of the light: of 120 planets with a measured mass and 120 signals that observers traced to a neighbour, the programs got 107 and 108 right and 0 and 0 wrong, and left the rest open (this is after a numerical fault was mended; before that, one planet was called wrong).
- Odds: of 63 signals that are known to be pairs of stars 4 pass the limits of the odds, and of 41 planets with a measured mass 36 do. The odds alone let some false signals through; the other rules have to catch them.
- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.

## Files in this folder

- [TOI-7952_TIC-128703021.json](TOI-7952_TIC-128703021.json): machine-readable summary
- [TOI-7952.01_transit_folded_light.csv](TOI-7952.01_transit_folded_light.csv): the numbers that the folded light in TOI-7952.01_transit.svg is drawn with
- [TOI-7952.01_folded-light.csv](TOI-7952.01_folded-light.csv), [TOI-7952.01_transits.csv](TOI-7952.01_transits.csv): folded light curve and individual transits
- [TOI-7952_TIC-128703021_light-curve-files.csv](TOI-7952_TIC-128703021_light-curve-files.csv): public input files with address, size, and SHA-256
- [record/](record/): measurements, trials, fit samples, and prior-work search
- Program equations and published sources: [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json)

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
