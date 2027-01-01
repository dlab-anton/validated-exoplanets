# TIC 235713297.01: a statistically validated planet, 3.7 Earth radii, 14.0663 days

I first published TIC 235713297.01 on 2026-12-11 ([10.5281/zenodo.25097930](https://doi.org/10.5281/zenodo.25097930), December 2026). Here I measure it again with one program; it is not a new discovery. TIC 235713297.01 is a statistically validated planet around TIC 235713297, 362 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 235713297.01 | 14.06635 | 3.74 | 0.27 % | 0.12 % | 0.068 % | validated |

- TIC 235713297.01: first published on 2026-12-11, [10.5281/zenodo.25097930](https://doi.org/10.5281/zenodo.25097930); measured again with the current program. Period 14.06636 days then, 14.06635 days now; radius 3.60 Earth radii then, 3.74 Earth radii now.

![Folded light and single transits of TIC 235713297.01, period 14.06635 days](TIC-235713297.01_transit.svg)

## Who found it

- In the lists I searched, TIC 235713297.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.

Earlier work was searched on 2026-12-11, before the first publication on 2026-12-11 ([10.5281/zenodo.25097930](https://doi.org/10.5281/zenodo.25097930)).

## Why it passes as a planet

- Public TESS light curves show 30 repeating dips of TIC 235713297.01 every 14.06635 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.068 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-235713297.json](TIC-235713297.json).
- Public light-curve file list: [TIC-235713297_light-curve-files.csv](TIC-235713297_light-curve-files.csv).
- Folded light and transit tables: [TIC-235713297.01_transit_folded_light.csv](TIC-235713297.01_transit_folded_light.csv) (the numbers of the picture), [TIC-235713297.01_folded-light.csv](TIC-235713297.01_folded-light.csv), [TIC-235713297.01_transits.csv](TIC-235713297.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 235713297, Gaia DR3 and DR4 1709289476482799872, 2MASS J16531270+7938129, WISE J165312.61+793812.4, TYC 4576-01113-1.
- Alternate spellings: TIC-235713297, TIC235713297.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
