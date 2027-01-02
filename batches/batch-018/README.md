# Batch 18, 2027-01-02: 15 statistically validated planets

By Anton Wilhelm Doos. I did not measure planet masses. Statistical validation is not dynamical confirmation. This work has not been reviewed by referees for a journal.

| Planet | Also | Period (days) | Earth radii | Chance of another cause | Status |
|---|---|---|---|---|---|
| [EPIC 210423938.01](../../stars/EPIC-210423938_TIC-242994397/README.md) | TIC 242994397 | 19.86061 | 1.97 | 1.1 % | validated |
| [KOI-4818.01](../../stars/KOI-4818_TIC-159049890/README.md) | TIC 159049890 | 3.79898 | 1.07 | 0.82 % | validated |
| [KOI-7506.01](../../stars/KOI-7506_TIC-26885539/README.md) | TIC 26885539 | 11.84312 | 2.45 | 0.17 % | validated |
| [TOI-2402.01](../../stars/TOI-2402_TIC-1525480/README.md) | TIC 1525480 | 5.50950 | 8.45 | 1.4 % | validated |
| [TOI-2635.01](../../stars/TOI-2635_TIC-358557578/README.md) | TIC 358557578 | 7.45474 | 15.23 | 0.13 % | validated |
| [TOI-2997.01](../../stars/TOI-2997_TIC-35652085/README.md) | TIC 35652085 | 2.20586 | 17.17 | 0.66 % | validated |
| [TOI-3414.01](../../stars/TOI-3414_TIC-131348451/README.md) | TIC 131348451 | 9.73558 | 11.81 | 0.023 % | validated |
| [TOI-4085.01](../../stars/TOI-4085_TIC-336840314/README.md) | TIC 336840314 | 2.82844 | 9.67 | 0.29 % | validated |
| [TOI-5227.01](../../stars/TOI-5227_TIC-313453776/README.md) | TIC 313453776 | 3.73253 | 9.05 | 1.2 % | validated |
| [TOI-5765.01](../../stars/TOI-5765_TIC-397763985/README.md) | TIC 397763985 | 3.87804 | 10.71 | 0.27 % | validated |
| [TOI-5834.01](../../stars/TOI-5834_TIC-281118572/README.md) | TIC 281118572 | 3.52430 | 11.44 | 0.67 % | validated |
| [TOI-5912.01](../../stars/TOI-5912_TIC-16538820/README.md) | TIC 16538820 | 6.90430 | 15.68 | 0.44 % | validated |
| [TOI-6538.01](../../stars/TOI-6538_TIC-306248357/README.md) | TIC 306248357 | 5.71801 | 10.60 | 0.19 % | validated |
| [TOI-6562.01](../../stars/TOI-6562_TIC-368713985/README.md) | TIC 368713985 | 4.09372 | 16.48 | 0.0078 % | validated |
| [TOI-7507.01](../../stars/TOI-7507_TIC-397231954/README.md) | TIC 397231954 | 17.28464 | 10.86 | 0.052 % | validated |

Above 8 Earth radii, giant planets, brown dwarfs and small stars overlap in size. Transit odds alone cannot separate them. I use Gaia Data Release 4 epoch radial velocities, circular orbits and host masses at +1σ. All 3σ upper limits fall below the NASA Exoplanet Archive limit of 30 Jupiter masses. The International Astronomical Union deuterium burning boundary is 13 Jupiter masses. Residual chances include eccentric orbits.

| Planet | 3σ limit (Jupiter masses) | Chance of 30 or more |
|---|---|---|
| TOI-2402.01 | 27.58 | 0.000865 |
| TOI-2635.01 | 29.05 | 1.13e-05 |
| TOI-2997.01 | 17.84 | 4.51e-08 |
| TOI-3414.01 | 21.84 | 7.55e-07 |
| TOI-4085.01 | 8.05 | 9.81e-18 |
| TOI-5227.01 | 16.78 | 2.98e-11 |
| TOI-5765.01 | 15.83 | 1.81e-08 |
| TOI-5834.01 | 21.24 | 5.07e-08 |
| TOI-5912.01 | 29.01 | 8.93e-07 |
| TOI-6538.01 | 23.11 | 2.05e-06 |
| TOI-6562.01 | 19.95 | 2.09e-08 |
| TOI-7507.01 | 16.53 | 3.38e-09 |

Updated stars that were public already: [TIC-120444365](../../stars/TIC-120444365/README.md), [TIC-224299081](../../stars/TIC-224299081/README.md), [TOI-1449_TIC-356158613](../../stars/TOI-1449_TIC-356158613/README.md). Each says in its last lines what changed.

[`planets.csv`](planets.csv) lists all values.

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

Written in the format that Askully suggests (askully.org).

Version 1.0.0, updated 2027-01-02: batch 18: 15 validated planets added or updated; updated TIC-120444365, TIC-224299081. Each batch has its own Zenodo record; full history is in [log.jsonl](../../log.jsonl).
