# TOI-4639: 2 statistically validated planets, .01 (3.9907 days), .02 (13.0781 days) (TIC 91251292)

I first published these 2 planets around TOI-4639 (TIC 91251292), 206 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-4639 (TIC 91251292), 206 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4639.01 | 3.99067 | 2.88 | 1.4 % | 0.49 % | 0.23 % | validated |
| TOI-4639.02 | 13.07808 | 3.32 | 1 % | 0.36 % | 0.18 % | validated |

- TOI-4639.01: first published on 2026-12-14, [10.5281/zenodo.25173264](https://doi.org/10.5281/zenodo.25173264); measured again with the current program. Period 3.99068 days then, 3.99067 days now; radius 2.81 Earth radii then, 2.88 Earth radii now.
- TOI-4639.02: first published on 2026-12-14, [10.5281/zenodo.25173264](https://doi.org/10.5281/zenodo.25173264); measured again with the current program. Period 13.07808 days then, 13.07808 days now; radius 3.32 Earth radii then, 3.32 Earth radii now.

![Folded light and single transits of TOI-4639.01, period 3.99067 days](TOI-4639.01_transit.svg)

![Folded light and single transits of TOI-4639.02, period 13.07808 days](TOI-4639.02_transit.svg)

## Who found it

- In the lists I searched, TOI-4639.01 was first listed by TESS project on 2021-11-19.
- In the lists I searched, TOI-4639.02 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user spencer on 2022-01-08.

Earlier work was searched on 2026-12-13, before the first publication on 2026-12-14 ([10.5281/zenodo.25173264](https://doi.org/10.5281/zenodo.25173264)).

## Why these pass as planets

- Public TESS light curves show 22 dips of TOI-4639.01 (3.99067 days) and 5 dips of TOI-4639.02 (13.07808 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent and 0.18 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4639_TIC-91251292.json](TOI-4639_TIC-91251292.json).
- Public light-curve file list: [TOI-4639_TIC-91251292_light-curve-files.csv](TOI-4639_TIC-91251292_light-curve-files.csv).
- Folded light and transit tables: [TOI-4639.01_transit_folded_light.csv](TOI-4639.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4639.01_folded-light.csv](TOI-4639.01_folded-light.csv), [TOI-4639.01_transits.csv](TOI-4639.01_transits.csv), [TOI-4639.02_transit_folded_light.csv](TOI-4639.02_transit_folded_light.csv) (the numbers of the picture), [TOI-4639.02_folded-light.csv](TOI-4639.02_folded-light.csv), [TOI-4639.02_transits.csv](TOI-4639.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4639, TIC 91251292, Gaia DR3 and DR4 98115096198891776, 2MASS J01491546+2142129, WISE J014915.48+214212.7.
- Alternate spellings: TOI4639, TIC-91251292, TIC91251292.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
