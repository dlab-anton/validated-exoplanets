# TOI-4040.01: a statistically validated planet, 3.0 Earth radii, 7.1357 days (TIC 356786657)

I first published TOI-4040.01 on 2026-12-20 ([10.5281/zenodo.25441252](https://doi.org/10.5281/zenodo.25441252), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4040.01 is a statistically validated planet around TOI-4040 (TIC 356786657), 292 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4040.01 | 7.13572 | 2.98 | 1.1 % | 0.47 % | 0.27 % | validated |

- TOI-4040.01: first published on 2026-12-20, [10.5281/zenodo.25441252](https://doi.org/10.5281/zenodo.25441252); measured again with the current program. Period 7.13572 days then, 7.13572 days now; radius 2.94 Earth radii then, 2.98 Earth radii now.

![Folded light and single transits of TOI-4040.01, period 7.13572 days](TOI-4040.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4040.01 was first listed by TESS project on 2021-06-23.

Earlier work was searched on 2026-12-20, before the first publication on 2026-12-20 ([10.5281/zenodo.25441252](https://doi.org/10.5281/zenodo.25441252)).

## Why it passes as a planet

- Public TESS light curves show 116 repeating dips of TOI-4040.01 every 7.13572 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 9 of 10 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.27 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4040_TIC-356786657.json](TOI-4040_TIC-356786657.json).
- Public light-curve file list: [TOI-4040_TIC-356786657_light-curve-files.csv](TOI-4040_TIC-356786657_light-curve-files.csv).
- Folded light and transit tables: [TOI-4040.01_transit_folded_light.csv](TOI-4040.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4040.01_folded-light.csv](TOI-4040.01_folded-light.csv), [TOI-4040.01_transits.csv](TOI-4040.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4040, TIC 356786657, Gaia DR3 and DR4 1657226776273991296, 2MASS J17542742+7729174, WISE J175427.48+772917.8.
- Alternate spellings: TOI4040, TIC-356786657, TIC356786657.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
