# TOI-4418: 2 statistically validated planets, .01 (7.6247 days), .02 (25.7093 days) (TIC 295593712)

I first published these 2 planets around TOI-4418 (TIC 295593712), 101 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-4418 (TIC 295593712), 101 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4418.01 | 7.62474 | 2.35 | 2.6 % | 0.64 % | 0.36 % | validated |
| TOI-4418.02 | 25.70934 | 3.09 | 0.5 % | 0.102 % | 0.073 % | validated |

- TOI-4418.01: first published on 2026-12-12, [10.5281/zenodo.25127560](https://doi.org/10.5281/zenodo.25127560); measured again with the current program. Period 7.62475 days then, 7.62474 days now; radius 2.28 Earth radii then, 2.35 Earth radii now.
- TOI-4418.02: first published on 2026-12-12, [10.5281/zenodo.25127560](https://doi.org/10.5281/zenodo.25127560); measured again with the current program. Period 25.70933 days then, 25.70934 days now; radius 3.05 Earth radii then, 3.09 Earth radii now.

![Folded light and single transits of TOI-4418.01, period 7.62474 days](TOI-4418.01_transit.svg)

![Folded light and single transits of TOI-4418.02, period 25.70934 days](TOI-4418.02_transit.svg)

## Who found it

- In the lists I searched, TOI-4418.01 was first listed by TESS project on 2021-08-27.
- In the lists I searched, TOI-4418.02 was first listed by TESS project on 2023-09-21.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25127560](https://doi.org/10.5281/zenodo.25127560)).

## Why these pass as planets

- Public TESS light curves show 23 dips of TOI-4418.01 (7.62474 days) and 7 dips of TOI-4418.02 (25.70934 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.36 percent and 0.073 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4418_TIC-295593712.json](TOI-4418_TIC-295593712.json).
- Public light-curve file list: [TOI-4418_TIC-295593712_light-curve-files.csv](TOI-4418_TIC-295593712_light-curve-files.csv).
- Folded light and transit tables: [TOI-4418.01_transit_folded_light.csv](TOI-4418.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4418.01_folded-light.csv](TOI-4418.01_folded-light.csv), [TOI-4418.01_transits.csv](TOI-4418.01_transits.csv), [TOI-4418.02_transit_folded_light.csv](TOI-4418.02_transit_folded_light.csv) (the numbers of the picture), [TOI-4418.02_folded-light.csv](TOI-4418.02_folded-light.csv), [TOI-4418.02_transits.csv](TOI-4418.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4418, TIC 295593712, Gaia DR3 and DR4 6432780709176553600, 2MASS J18152299-6835429, WISE J181523.08-683542.9.
- Alternate spellings: TOI4418, TIC-295593712, TIC295593712.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
