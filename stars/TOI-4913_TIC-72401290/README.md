# TOI-4913.01: a statistically validated planet, 4.6 Earth radii, 6.5430 days (TIC 72401290)

I first published TOI-4913.01 on 2026-12-19 ([10.5281/zenodo.25419744](https://doi.org/10.5281/zenodo.25419744), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4913.01 is a statistically validated planet around TOI-4913 (TIC 72401290), 201 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4913.01 | 6.54304 | 4.64 | 1.6 % | 0.53 % | 0.27 % | validated |

- TOI-4913.01: first published on 2026-12-19, [10.5281/zenodo.25419744](https://doi.org/10.5281/zenodo.25419744); measured again with the current program. Period 6.54305 days then, 6.54304 days now; radius 4.94 Earth radii then, 4.64 Earth radii now.

![Folded light and single transits of TOI-4913.01, period 6.54304 days](TOI-4913.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4913.01 was first listed by TESS project on 2021-12-21.

Earlier work was searched on 2026-12-19, before the first publication on 2026-12-19 ([10.5281/zenodo.25419744](https://doi.org/10.5281/zenodo.25419744)).

## Why it passes as a planet

- Public TESS light curves show 21 repeating dips of TOI-4913.01 every 6.54304 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.27 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.6 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4913_TIC-72401290.json](TOI-4913_TIC-72401290.json).
- Public light-curve file list: [TOI-4913_TIC-72401290_light-curve-files.csv](TOI-4913_TIC-72401290_light-curve-files.csv).
- Folded light and transit tables: [TOI-4913.01_transit_folded_light.csv](TOI-4913.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4913.01_folded-light.csv](TOI-4913.01_folded-light.csv), [TOI-4913.01_transits.csv](TOI-4913.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4913, TIC 72401290, Gaia DR3 and DR4 6132814175967145728, 2MASS J12282661-4604224, WISE J122826.59-460422.4.
- Alternate spellings: TOI4913, TIC-72401290, TIC72401290.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
