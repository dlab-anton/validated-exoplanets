# TOI-7957.01: a statistically validated planet, 1.8 Earth radii, 13.2444 days (TIC 464547401)

> Updated on 2026-12-31: corrected who listed the signal first.

TOI-7957.01 is a statistically validated planet around TOI-7957 (TIC 464547401), 62 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7957.01 | 13.24440 | 1.79 | 6.7 % | 1.4 % | 0.92 % | validated |

![Folded light and single transits of TOI-7957.01, period 13.24440 days](TOI-7957.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7957.01 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.

A search of 41 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 14 repeating dips of TOI-7957.01 every 13.24440 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 33 of 35 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.92 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.7 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7957_TIC-464547401.json](TOI-7957_TIC-464547401.json).
- Public light-curve file list: [TOI-7957_TIC-464547401_light-curve-files.csv](TOI-7957_TIC-464547401_light-curve-files.csv).
- Folded light and transit tables: [TOI-7957.01_transit_folded_light.csv](TOI-7957.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7957.01_folded-light.csv](TOI-7957.01_folded-light.csv), [TOI-7957.01_transits.csv](TOI-7957.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7957, TIC 464547401, Gaia DR3 and DR4 6435059343942224256, 2MASS J19021501-6521326, WISE J190215.12-652133.0.
- Alternate spellings: TOI7957, TIC-464547401, TIC464547401.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
