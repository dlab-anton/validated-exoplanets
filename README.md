# Statistically validated exoplanets from the public light of TESS, Kepler and K2

Public light curves from the Transiting Exoplanet Survey Satellite (TESS), Kepler, and K2 show repeating dips that can come from planets or from eclipsing stars. This catalogue lists 146 statistically validated planets around 130 stars, compiled by Anton Wilhelm Doos ([ORCID 0009-0003-5639-9452](https://orcid.org/0009-0003-5639-9452)). I did not measure planet masses, and this work has not been reviewed by referees for a journal.

![Catalogue overview: all validated planets](overview.svg)

## Batch 3

| Planet | Also | Period (days) | Earth radii | Chance of another cause | Status |
|---|---|---|---|---|---|
| [TIC 149927512.91](stars/TIC-149927512/README.md) | TIC 149927512 | 1.46468 | 0.92 | 0.82 % | validated |
| [TIC 322705950.91](stars/TIC-322705950/README.md) | TIC 322705950 | 10.86659 | 2.14 | 0.31 % | validated |
| [TOI-1056.01](stars/TOI-1056_TIC-421894914/README.md) | TIC 421894914 | 5.30797 | 2.51 | 0.2 % | validated |
| [TOI-1063.01](stars/TOI-1063_TIC-406976746/README.md) | TIC 406976746 | 10.06654 | 2.48 | 0.29 % | validated |
| [TOI-2446.01](stars/TOI-2446_TIC-142868621/README.md) | TIC 142868621 | 18.65113 | 3.32 | 0.14 % | validated |
| [TOI-3398.01](stars/TOI-3398_TIC-46999289/README.md) | TIC 46999289 | 6.21065 | 4.01 | 0.15 % | validated |
| [TOI-4107.01](stars/TOI-4107_TIC-232632239/README.md) | TIC 232632239 | 3.53231 | 3.01 | 0.19 % | validated |
| [TOI-6710.02](stars/TOI-6710_TIC-143842198/README.md) | TIC 143842198 | 34.15824 | 2.83 | 0.14 % | validated |
| [TOI-7288.01](stars/TOI-7288_TIC-405689470/README.md) | TIC 405689470 | 7.98710 | 2.99 | 0.2 % | validated |
| [TOI-7715.02](stars/TOI-7715_TIC-200001699/README.md) | TIC 200001699 | 6.88974 | 3.03 | 0.46 % | validated |
| [TOI-7727.01](stars/TOI-7727_TIC-386563408/README.md) | TIC 386563408 | 2.57664 | 2.84 | 0.19 % | validated |
| [TOI-7739.01](stars/TOI-7739_TIC-47055436/README.md) | TIC 47055436 | 1.34512 | 2.12 | 0.35 % | validated |
| [TOI-7753.01](stars/TOI-7753_TIC-38579332/README.md) | TIC 38579332 | 10.67811 | 3.15 | 0.11 % | validated |
| [TOI-7753.02](stars/TOI-7753_TIC-38579332/README.md) | TIC 38579332 | 4.86327 | 2.86 | 0.3 % | validated |
| [TOI-7851.01](stars/TOI-7851_TIC-73232401/README.md) | TIC 73232401 | 11.00743 | 3.75 | 0.25 % | validated |
| [TOI-7926.01](stars/TOI-7926_TIC-225040372/README.md) | TIC 225040372 | 7.57601 | 2.83 | 0.11 % | validated |

## All batches

| Batch | Day | Planets | DOI |
|---|---|---|---|
| [batch-003](batches/batch-003/README.md) | 2026-12-29 | 16 | [10.5281/zenodo.25771232](https://doi.org/10.5281/zenodo.25771232) |
| [batch-002](batches/batch-002/README.md) | 2026-12-29 | 106 | [10.5281/zenodo.25760107](https://doi.org/10.5281/zenodo.25760107) |
| [batch-001](batches/batch-001/README.md) | 2026-12-29 | 24 | [10.5281/zenodo.25750348](https://doi.org/10.5281/zenodo.25750348) |

## What happened

- 2026-12-29, batch-003: published, doi 10.5281/zenodo.25771232
- 2026-12-29, TOI-6710_TIC-143842198: replaced, why added signal 02
- 2026-12-29, TOI-6898_TIC-441158994, TOI-6851_TIC-350861689, TOI-6826_TIC-55450156, TOI-6640_TIC-167654347, TIC-462551899, TIC-440769121, TIC-363779498, TIC-32152429, TIC-313303774, TIC-231015381: replaced, why corrected who first listed the signal
- 2026-12-29, TIC-363779498: replaced, why added earlier doubt notes and measurements for TIC 363779498.91
- 2026-12-29, TOI-7047_TIC-31142436: replaced, why added earlier doubt notes and measurements for TOI-7047.01
- 2026-12-29, TOI-4172_TIC-359388309: replaced, why added earlier doubt notes and measurements for TOI-4172.01
- 2026-12-29, TOI-1449_TIC-356158613: replaced, why added earlier doubt notes and measurements for TOI-1449.01
- 2026-12-29, batch-002: published, doi 10.5281/zenodo.25760107
- 2026-12-29, batch-002: published, doi 10.5281/zenodo.25757116
- 2026-12-29, batch-001: published, doi 10.5281/zenodo.25750348

## How to read it

Each star has a folder under `stars/` with a short summary (`README.md`), a transit plot, and the full rules table (`RULES.md`).

Validations use public light curves, pixel images, and TRICERATOPS (a statistical validation program) with Gaia limits. Each star's page shows how individual checks affect the odds. With public TRICERATOPS alone, 27 of the 146 planets pass both limits. Another 20 pass once pixel images exclude neighbouring stars. The other 99 also need Gaia's limits on unseen companions. 19 of these 146 planets pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP). Signals still under review are omitted, and omission does not mean a signal is false.
For programs, [planets.csv](planets.csv) lists all planets, and `stars/STAR/STAR.json` holds each star's full record.

## How to check

Run [again.py](programs/6b41a388d5fb/src/astronomy/again.py) (`python3 programs/6b41a388d5fb/src/astronomy/again.py stars/STAR`) to recheck every number, rule, picture, and page of one star locally.
Run [findings.py](programs/6b41a388d5fb/src/astronomy/findings.py) (`python3 programs/6b41a388d5fb/src/astronomy/findings.py check .`) to check all stars and verify the log. Both need Python 3.12 or later only.
Run [twice](programs/6b41a388d5fb/tools/twice) (`python3 programs/6b41a388d5fb/src/astronomy/twice.py --odds stars/STAR`) to download the public archive files again and repeat the published false-positive probability and verdict in one command ([README.md](programs/6b41a388d5fb/README.md) lists dependencies).

## How the programs were tested

Measured calibrations and blind tests with planted planets are in [laws/](laws/README.md), each with its frozen plan, hash, seed, and result.

## How to cite

Anton Wilhelm Doos, “Statistically validated exoplanets from the public light of TESS, Kepler and K2”, https://github.com/dlab-anton/validated-exoplanets. Each batch has its own Zenodo DOI in the table above.
The transit signals were found by the TESS, Kepler and K2 projects and by the discoverers named in each star folder; please cite them as well.
Gaia data come from the European Space Agency (ESA) Gaia Data Processing and Analysis Consortium (DPAC).
Licences: results (`stars/`, `batches/`, `planets.*`, `README.md`, plots, tables, paper, records) are under CC-BY-4.0; programs in `programs/` (and scripts in `laws/`) are under the MIT License ([LICENSE](programs/6b41a388d5fb/LICENSE) and [NOTICE.md](programs/6b41a388d5fb/NOTICE.md)).

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [basis.json](programs/6b41a388d5fb/src/astronomy/basis.json).

Written in the format that Askully suggests (askully.org).

Version 3.0.0, updated 2026-12-29: recorded DOI 10.5281/zenodo.25771232 for batch-003. Earlier versions remain in [log.jsonl](log.jsonl).
