# TOI-5990.01: a statistically validated planet, 2.4 Earth radii, 38.9449 days (TIC 29385858)

TOI-5990.01 is a statistically validated planet around TOI-5990 (TIC 29385858), 102 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5990.01 | 38.94489 | 2.35 | 3.2 % | 0.71 % | 0.4 % | validated |

![Folded light and single transits of TOI-5990.01, period 38.94489 days](TOI-5990.01_transit.svg)

## Who found it

- TOI-5990.01 was also reported by TESS project (2022) and the Exoplanet Follow-up Observing Program (ExoFOP) (date unknown). The order of the reports is unknown. The TESS mission's own signal search detected the signal too.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 4 repeating dips of TOI-5990.01 every 38.94489 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.2 % and 0.27 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found


TOI-5990.01 — 25 more findings (12 works) could count against it: the chance of another cause, the shape of the dip and the strength of the signal. My own measurements answer each one. Chance of another cause 0.4023%, below my limit of 1.5%. Difference between odd and even dips 0.3663 sigma, below my limit of 3 sigma. Strongest second dip 3.58 sigma. Signal above the noise 10.56 sigma, above my limit of 7 sigma. 4 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/b70e365ddd63/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5990_TIC-29385858.json](TOI-5990_TIC-29385858.json).
- Public light-curve file list: [TOI-5990_TIC-29385858_light-curve-files.csv](TOI-5990_TIC-29385858_light-curve-files.csv).
- Folded light and transit tables: [TOI-5990.01_transit_folded_light.csv](TOI-5990.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5990.01_folded-light.csv](TOI-5990.01_folded-light.csv), [TOI-5990.01_transits.csv](TOI-5990.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/b70e365ddd63/src/astronomy/again.py) (`python3 ../../programs/b70e365ddd63/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/b70e365ddd63/src/astronomy/twice.py --odds .` (or [twice](../../programs/b70e365ddd63/tools/twice)).
- Star identifiers: TOI-5990, TIC 29385858, Gaia DR3 and DR4 1382931404334144128, 2MASS J15553958+4008133, WISE J155539.63+400813.3.
- Alternate spellings: TOI5990, TIC-29385858, TIC29385858.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-01: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
