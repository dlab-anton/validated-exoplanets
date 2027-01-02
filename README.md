# 🐦 Turnstone Exoplanet Catalog

*Statistically validated planets from the public light of TESS, Kepler and K2*

This catalog lists 906 planets around 815 stars. Each one began as a repeating dip in a star's public light curve. Turnstone, the open software in this repository, tested each dip against other causes, such as eclipsing stars, and kept the signals that passed every rule.

The planets are newly validated: a search of public planet lists and papers found no earlier validation or confirmation by others. Planet masses were not measured, and this work has not been refereed by a journal.

Each planet has its own page with the light curve, the test results and credit to whoever listed the signal first. [How to check](#how-to-check) explains how to repeat the tests.

![Catalog overview: all validated planets](overview.svg)

For scale: on 2 January 2027, the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) listed 6,488 known planets. The 906 planets here are not among them; their number equals 14.0 % of that total.

## At a glance

| Item | Value |
|---|---|
| Validated planets | 906 around 815 stars |
| Periods | 0.53032 to 355.85498 days |
| Radii | 0.70 to 17.17 Earth radii |
| Interactive table | [planets.html](planets.html) (searchable by planet and star name) |
| Machine table | [planets_1.csv](planets_1.csv), [planets_2.csv](planets_2.csv) |

## Batch 18

| Planet | Also | Period (days) | Earth radii | Chance of another cause | Status |
|---|---|---|---|---|---|
| [EPIC 210423938.01](stars/EPIC-210423938_TIC-242994397/README.md) | TIC 242994397 | 19.86061 | 1.97 | 1.1 % | validated |
| [KOI-4818.01](stars/KOI-4818_TIC-159049890/README.md) | TIC 159049890 | 3.79898 | 1.07 | 0.82 % | validated |
| [KOI-7506.01](stars/KOI-7506_TIC-26885539/README.md) | TIC 26885539 | 11.84312 | 2.45 | 0.17 % | validated |
| [TOI-2402.01](stars/TOI-2402_TIC-1525480/README.md) | TIC 1525480 | 5.50950 | 8.45 | 1.4 % | validated |
| [TOI-2635.01](stars/TOI-2635_TIC-358557578/README.md) | TIC 358557578 | 7.45474 | 15.23 | 0.13 % | validated |
| [TOI-2997.01](stars/TOI-2997_TIC-35652085/README.md) | TIC 35652085 | 2.20586 | 17.17 | 0.66 % | validated |
| [TOI-3414.01](stars/TOI-3414_TIC-131348451/README.md) | TIC 131348451 | 9.73558 | 11.81 | 0.023 % | validated |
| [TOI-4085.01](stars/TOI-4085_TIC-336840314/README.md) | TIC 336840314 | 2.82844 | 9.67 | 0.29 % | validated |
| [TOI-5227.01](stars/TOI-5227_TIC-313453776/README.md) | TIC 313453776 | 3.73253 | 9.05 | 1.2 % | validated |
| [TOI-5765.01](stars/TOI-5765_TIC-397763985/README.md) | TIC 397763985 | 3.87804 | 10.71 | 0.27 % | validated |
| [TOI-5834.01](stars/TOI-5834_TIC-281118572/README.md) | TIC 281118572 | 3.52430 | 11.44 | 0.67 % | validated |
| [TOI-5912.01](stars/TOI-5912_TIC-16538820/README.md) | TIC 16538820 | 6.90430 | 15.68 | 0.44 % | validated |
| [TOI-6538.01](stars/TOI-6538_TIC-306248357/README.md) | TIC 306248357 | 5.71801 | 10.60 | 0.19 % | validated |
| [TOI-6562.01](stars/TOI-6562_TIC-368713985/README.md) | TIC 368713985 | 4.09372 | 16.48 | 0.0078 % | validated |
| [TOI-7507.01](stars/TOI-7507_TIC-397231954/README.md) | TIC 397231954 | 17.28464 | 10.86 | 0.052 % | validated |

Planets above 8 Earth radii also passed a mass test: Gaia velocities keep each of them below 30 Jupiter masses, the NASA Exoplanet Archive's limit for planets. Each planet's page gives its own limit.

## All batches

| Batch | Day | Planets | DOI |
|---|---|---|---|
| [batch-018](batches/batch-018/README.md) | 2027-01-02 | 15 | [10.5281/zenodo.25897679](https://doi.org/10.5281/zenodo.25897679) |
| [batch-017](batches/batch-017/README.md) | 2027-01-02 | 21 | [10.5281/zenodo.25892169](https://doi.org/10.5281/zenodo.25892169) |
| [batch-016](batches/batch-016/README.md) | 2027-01-02 | 23 | [10.5281/zenodo.25893923](https://doi.org/10.5281/zenodo.25893923) |
| [batch-015](batches/batch-015/README.md) | 2027-01-01 | 32 | [10.5281/zenodo.25872728](https://doi.org/10.5281/zenodo.25872728) |
| [batch-014](batches/batch-014/README.md) | 2027-01-01 | 47 | [10.5281/zenodo.25868905](https://doi.org/10.5281/zenodo.25868905) |
| [batch-013](batches/batch-013/README.md) | 2026-12-31 | 25 | [10.5281/zenodo.25844260](https://doi.org/10.5281/zenodo.25844260) |
| [batch-012](batches/batch-012/README.md) | 2026-12-31 | 11 | [10.5281/zenodo.25833640](https://doi.org/10.5281/zenodo.25833640) |
| [batch-011](batches/batch-011/README.md) | 2026-12-31 | 26 | [10.5281/zenodo.25889293](https://doi.org/10.5281/zenodo.25889293) |
| [batch-010](batches/batch-010/README.md) | 2026-12-30 | 114 | [10.5281/zenodo.25796517](https://doi.org/10.5281/zenodo.25796517) |
| [batch-009](batches/batch-009/README.md) | 2026-12-30 | 126 | [10.5281/zenodo.25791362](https://doi.org/10.5281/zenodo.25791362) |
| [batch-008](batches/batch-008/README.md) | 2026-12-30 | 106 | [10.5281/zenodo.25786379](https://doi.org/10.5281/zenodo.25786379) |
| [batch-007](batches/batch-007/README.md) | 2026-12-30 | 61 | [10.5281/zenodo.25779271](https://doi.org/10.5281/zenodo.25779271) |
| [batch-006](batches/batch-006/README.md) | 2026-12-30 | 81 | [10.5281/zenodo.25777712](https://doi.org/10.5281/zenodo.25777712) |
| [batch-005](batches/batch-005/README.md) | 2026-12-30 | 29 | [10.5281/zenodo.25776163](https://doi.org/10.5281/zenodo.25776163) |
| [batch-004](batches/batch-004/README.md) | 2026-12-30 | 49 | [10.5281/zenodo.25774574](https://doi.org/10.5281/zenodo.25774574) |
| [batch-003](batches/batch-003/README.md) | 2026-12-29 | 16 | [10.5281/zenodo.25771232](https://doi.org/10.5281/zenodo.25771232) |
| [batch-002](batches/batch-002/README.md) | 2026-12-29 | 106 | [10.5281/zenodo.25760107](https://doi.org/10.5281/zenodo.25760107) |
| [batch-001](batches/batch-001/README.md) | 2026-12-29 | 24 | [10.5281/zenodo.25750348](https://doi.org/10.5281/zenodo.25750348) |

## Withdrawn

Planets whose validation I withdrew stay listed and say WITHDRAWN in their first line. Each page gives the reason. Some may still be planets.

| Planet | Also | Period (days) | Earth radii | Chance of another cause | Status |
|---|---|---|---|---|---|
| [EPIC 211552050.01](stars/EPIC-211552050_TIC-46364379/README.md) | TIC 46364379 | 3.54462 | 1.89 | 0.96 % | withdrawn |
| [KOI-5336.01](stars/KOI-5336_TIC-158316820/README.md) | TIC 158316820 | 265.69688 | 2.83 | 0.23 % | withdrawn |
| [KOI-7764.01](stars/KOI-7764_TIC-137408113/README.md) | TIC 137408113 | 227.80202 | 2.38 | 0.29 % | withdrawn |
| [TIC 231080232.01](stars/TIC-231080232/README.md) | TIC 231080232 | 12.55422 | 2.12 | 0.53 % | withdrawn |
| [TIC 410150922.91](stars/TIC-410150922/README.md) | TIC 410150922 | 17.93462 | 2.41 | 0.5 % | withdrawn |
| [TOI-2112.03](stars/TOI-2112_TIC-427320001/README.md) | TIC 427320001 | 28.37145 | 3.79 | 0.21 % | withdrawn |

## Changes

6 stars have a withdrawn planet, and no other verdict has changed after publication. [CHANGELOG.md](CHANGELOG.md) lists every addition and correction by batch, and each batch is a [release](https://github.com/dlab-anton/turnstone-exoplanet-catalog/releases).

## How to read it

Each star has a folder under `stars/` with a short summary (`README.md`), a transit plot, and the full rules table (`RULES.md`).

Validations use public light curves, pixel images, and TRICERATOPS (a statistical validation program) with Gaia limits. Each star's page shows how individual checks affect the odds. With public TRICERATOPS alone, 223 of the 906 planets pass both limits. Another 62 pass once pixel images exclude neighbouring stars. The other 621 also need Gaia's limits on unseen companions. 161 of these 906 planets pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP). Signals still under review are omitted, and omission does not mean a signal is false.
For programs, [planets_1.csv](planets_1.csv), [planets_2.csv](planets_2.csv) lists all planets, and `stars/STAR/STAR.json` holds each star's full record.

## The software

Turnstone starts from the name of a star. It fetches the public data, measures the transits, looks at the neighbouring stars, works out the chance of another cause with TRICERATOPS and Gaia limits, and decides by fixed rules. The program is open: [programs/a14ff68b79a1](programs/a14ff68b79a1/README.md) is the version that checks this catalog. In file names and commands it still has its working name, `autolab`.

## How to check

Run [again.py](programs/a14ff68b79a1/src/astronomy/again.py) (`python3 programs/a14ff68b79a1/src/astronomy/again.py stars/STAR`) to recheck every number, rule, picture, and page of one star locally.
Run [findings.py](programs/a14ff68b79a1/src/astronomy/findings.py) (`python3 programs/a14ff68b79a1/src/astronomy/findings.py check .`) to check all stars and verify the log. Both need Python 3.12 or later only.
Run [twice](programs/a14ff68b79a1/tools/twice) (`python3 programs/a14ff68b79a1/src/astronomy/twice.py --odds stars/STAR`) to download the public archive files again and repeat the published false-positive probability and verdict in one command ([README.md](programs/a14ff68b79a1/README.md) lists dependencies).

[checks/half_orbit.csv](checks/half_orbit.csv) gives the half-orbit check (form MB) for earlier signals of the Transiting Exoplanet Survey Satellite (TESS). Depth and error are in parts per million.

## How the programs were tested

Measured calibrations and blind tests with planted planets are in [laws/](laws/README.md), each with its frozen plan, hash, seed, and result.

## How to cite

Anton Wilhelm Doos ([ORCID 0009-0003-5639-9452](https://orcid.org/0009-0003-5639-9452)), “Turnstone Exoplanet Catalog: statistically validated planets from the public light of TESS, Kepler and K2”, https://github.com/dlab-anton/turnstone-exoplanet-catalog. Each batch has its own Zenodo DOI in the table above.
The transit signals were found by the TESS, Kepler and K2 projects and by the discoverers named in each star folder; please cite them as well.
Gaia data come from the European Space Agency (ESA) Gaia Data Processing and Analysis Consortium (DPAC).
Licences: results (`stars/`, `batches/`, `planets.*`, `README.md`, plots, tables, paper, records) are under CC-BY-4.0; programs in `programs/` (and scripts in `laws/`) are under the MIT License ([LICENSE](programs/a14ff68b79a1/LICENSE) and [NOTICE.md](programs/a14ff68b79a1/NOTICE.md)).

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [basis.json](programs/a14ff68b79a1/src/astronomy/basis.json).

Written in the format that Askully suggests (askully.org).

Version 18.0.0, updated 2027-01-02: recorded DOI 10.5281/zenodo.25897679 for batch-018. Earlier versions remain in [log.jsonl](log.jsonl).
