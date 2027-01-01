# TIC 198384864.91: a statistically validated planet, 2.8 Earth radii, 17.0547 days

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

I first published TIC 198384864.91 on 2026-12-11 ([10.5281/zenodo.25107120](https://doi.org/10.5281/zenodo.25107120), December 2026). Here I measure it again with one program; it is not a new discovery. TIC 198384864.91 is a statistically validated planet around TIC 198384864, 263 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 198384864.91 | 17.05474 | 2.85 | 0.54 % | 0.23 % | 0.15 % | validated |

- TIC 198384864.91: first published on 2026-12-11, [10.5281/zenodo.25107120](https://doi.org/10.5281/zenodo.25107120); measured again with the current program. Period 17.05476 days then, 17.05474 days now; radius 2.73 Earth radii then, 2.85 Earth radii now.

![Folded light and single transits of TIC 198384864.91, period 17.05474 days](TIC-198384864.91_transit.svg)

## Who found it

- In the lists I searched, TIC 198384864.91 was first listed by the TESS mission's own signal search.

Earlier work was searched on 2026-12-11, before the first publication on 2026-12-11 ([10.5281/zenodo.25107120](https://doi.org/10.5281/zenodo.25107120)).

## Why it passes as a planet

- Public TESS light curves show 35 repeating dips of TIC 198384864.91 every 17.05474 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.15 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-198384864.json](TIC-198384864.json).
- Public light-curve file list: [TIC-198384864_light-curve-files.csv](TIC-198384864_light-curve-files.csv).
- Folded light and transit tables: [TIC-198384864.91_transit_folded_light.csv](TIC-198384864.91_transit_folded_light.csv) (the numbers of the picture), [TIC-198384864.91_folded-light.csv](TIC-198384864.91_folded-light.csv), [TIC-198384864.91_transits.csv](TIC-198384864.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 198384864, Gaia DR3 and DR4 1420295558225020416, 2MASS J17110027+5524113, WISE J171100.25+552411.0, TYC 3891-00090-1.
- Alternate spellings: TIC-198384864, TIC198384864.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
