# TOI-5229.01: a statistically validated planet, 3.6 Earth radii, 5.9185 days (TIC 288428649)

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

I first published TOI-5229.01 on 2026-12-18 ([10.5281/zenodo.25388810](https://doi.org/10.5281/zenodo.25388810), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-5229.01 is a statistically validated planet around TOI-5229 (TIC 288428649), 270 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5229.01 | 5.91847 | 3.56 | 0.73 % | 0.27 % | 0.22 % | validated |

- TOI-5229.01: first published on 2026-12-18, [10.5281/zenodo.25388810](https://doi.org/10.5281/zenodo.25388810); measured again with the current program. Period 5.91846 days then, 5.91847 days now; radius 3.53 Earth radii then, 3.56 Earth radii now.

![Folded light and single transits of TOI-5229.01, period 5.91847 days](TOI-5229.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5229.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user spencer on 2021-11-30.

Earlier work was searched on 2026-12-18, before the first publication on 2026-12-18 ([10.5281/zenodo.25388810](https://doi.org/10.5281/zenodo.25388810)).

## Why it passes as a planet

- Public TESS light curves show 138 repeating dips of TOI-5229.01 every 5.91847 days. One dip of TOI-5229.01, on barycentric Julian day 2459581.46, reads −192 ± 385 parts per million where the others give 1,494. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5229_TIC-288428649.json](TOI-5229_TIC-288428649.json).
- Public light-curve file list: [TOI-5229_TIC-288428649_light-curve-files.csv](TOI-5229_TIC-288428649_light-curve-files.csv).
- Folded light and transit tables: [TOI-5229.01_transit_folded_light.csv](TOI-5229.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5229.01_folded-light.csv](TOI-5229.01_folded-light.csv), [TOI-5229.01_transits.csv](TOI-5229.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5229, TIC 288428649, Gaia DR3 and DR4 1705361780430398464, 2MASS J17560853+7812484, WISE J175608.52+781247.6.
- Alternate spellings: TOI5229, TIC-288428649, TIC288428649.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
