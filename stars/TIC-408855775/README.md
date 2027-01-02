# TIC 408855775.01: a statistically validated planet, 4.5 Earth radii, 1.5899 days

TIC 408855775.01 is a statistically validated planet around TIC 408855775, 510 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 408855775.01 | 1.58987 | 4.46 | 2.6 % | 0.27 % | 0.17 % | validated |

![Folded light and single transits of TIC 408855775.01, period 1.58987 days](TIC-408855775.01_transit.svg)

## Who found it

- TIC 408855775.01 was also reported by Lafarga and co-authors in Zenodo record 19661443 (2026) and the Exoplanet Follow-up Observing Program (ExoFOP) (date unknown). The order of the reports is unknown.

A search of 43 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public TESS light curves show 42 repeating dips of TIC 408855775.01 every 1.58987 days. 2 dips of TIC 408855775.01 do not read as deep as the others, so something else lies on them or they are missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.17 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 % and 2.1 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-408855775.json](TIC-408855775.json).
- Public light-curve file list: [TIC-408855775_light-curve-files.csv](TIC-408855775_light-curve-files.csv).
- Folded light and transit tables: [TIC-408855775.01_transit_folded_light.csv](TIC-408855775.01_transit_folded_light.csv) (the numbers of the picture), [TIC-408855775.01_folded-light.csv](TIC-408855775.01_folded-light.csv), [TIC-408855775.01_transits.csv](TIC-408855775.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 408855775, Gaia DR3 2994013833661514752, Gaia DR4 2994013837961154688, 2MASS J06070898-1412006, WISE J060708.97-141200.7.
- Alternate spellings: TIC-408855775, TIC408855775.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
