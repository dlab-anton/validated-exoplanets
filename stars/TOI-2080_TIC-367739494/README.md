# TOI-2080: 2 statistically validated planets, .01 (63.5831 days), .02 (29.3351 days) (TIC 367739494)

> Updated on 2026-12-31: corrected who listed the signal first.

I first published these 2 planets around TOI-2080 (TIC 367739494), 140 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-2080 (TIC 367739494), 140 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2080.01 | 63.58314 | 3.11 | 1.3 % | 0.43 % | 0.2 % | validated |
| TOI-2080.02 | 29.33506 | 1.87 | 5 % | 1.52 % | 0.76 % | validated |

- TOI-2080.01: first published on 2026-12-13, [10.5281/zenodo.25149969](https://doi.org/10.5281/zenodo.25149969); measured again with the current program. Period 63.58313 days then, 63.58314 days now; radius 3.20 Earth radii then, 3.11 Earth radii now.
- TOI-2080.02: first published on 2026-12-13, [10.5281/zenodo.25149969](https://doi.org/10.5281/zenodo.25149969); measured again with the current program. Period 29.33533 days then, 29.33506 days now; radius 1.97 Earth radii then, 1.87 Earth radii now.

![Folded light and single transits of TOI-2080.01, period 63.58314 days](TOI-2080.01_transit.svg)

![Folded light and single transits of TOI-2080.02, period 29.33506 days](TOI-2080.02_transit.svg)

## Who found it

- In the lists I searched, TOI-2080.01 was first listed by TESS project on 2020-07-15.
- In the lists I searched, TOI-2080.02 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by TESS project on 2026-10-08.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-13 ([10.5281/zenodo.25149969](https://doi.org/10.5281/zenodo.25149969)).

## Why these pass as planets

- Public TESS light curves show 6 dips of TOI-2080.01 (63.58314 days) and 13 dips of TOI-2080.02 (29.33506 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.2 percent and 0.76 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (5 %); Gaia's limits on unseen companions bring it down.
- TOI-2080.02 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2080_TIC-367739494.json](TOI-2080_TIC-367739494.json).
- Public light-curve file list: [TOI-2080_TIC-367739494_light-curve-files.csv](TOI-2080_TIC-367739494_light-curve-files.csv).
- Folded light and transit tables: [TOI-2080.01_transit_folded_light.csv](TOI-2080.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2080.01_folded-light.csv](TOI-2080.01_folded-light.csv), [TOI-2080.01_transits.csv](TOI-2080.01_transits.csv), [TOI-2080.02_transit_folded_light.csv](TOI-2080.02_transit_folded_light.csv) (the numbers of the picture), [TOI-2080.02_folded-light.csv](TOI-2080.02_folded-light.csv), [TOI-2080.02_transits.csv](TOI-2080.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2080, TIC 367739494, Gaia DR3 and DR4 1709557443786770944, 2MASS J16413207+8002443, WISE J164131.95+800244.8.
- Alternate spellings: TOI2080, TIC-367739494, TIC367739494.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
