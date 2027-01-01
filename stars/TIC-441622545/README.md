# TIC 441622545.01: a statistically validated planet, 3.5 Earth radii, 4.5815 days

TIC 441622545.01 is a statistically validated planet around TIC 441622545, 155 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 441622545.01 | 4.58153 | 3.53 | 2.8 % | 0.18 % | 0.105 % | validated |

![Folded light and single transits of TIC 441622545.01, period 4.58153 days](TIC-441622545.01_transit.svg)

## Who found it

- TIC 441622545.01 was reported earlier by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto (2022).

A search of 43 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public TESS light curves show 32 repeating dips of TIC 441622545.01 every 4.58153 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.105 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.8 % and 2.2 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/97cce6141658/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-441622545.json](TIC-441622545.json).
- Public light-curve file list: [TIC-441622545_light-curve-files.csv](TIC-441622545_light-curve-files.csv).
- Folded light and transit tables: [TIC-441622545.01_folded-light.csv](TIC-441622545.01_folded-light.csv), [TIC-441622545.01_transits.csv](TIC-441622545.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/97cce6141658/src/astronomy/again.py) (`python3 ../../programs/97cce6141658/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/97cce6141658/src/astronomy/twice.py --odds .` (or [twice](../../programs/97cce6141658/tools/twice)).
- Star identifiers: TIC 441622545, Gaia DR3 and DR4 1135130105095821440, 2MASS J08015210+7352056, WISE J080152.03+735205.4, APASS 60236832.
- Alternate spellings: TIC-441622545, TIC441622545.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-01: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
