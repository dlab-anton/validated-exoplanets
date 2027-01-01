# TOI-7357: 2 statistically validated planets, .91 (16.0871 days), .92 (32.7486 days) (TIC 270494650)

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

I first published these 2 planets around TOI-7357 (TIC 270494650), 309 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-7357 (TIC 270494650), 309 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7357.91 | 16.08711 | 2.99 | 2 % | 0.86 % | 0.43 % | validated |
| TOI-7357.92 | 32.74859 | 3.20 | 1.3 % | 0.56 % | 0.31 % | validated |

- TOI-7357.91: first published on 2026-12-21, [10.5281/zenodo.25480164](https://doi.org/10.5281/zenodo.25480164); measured again with the current program. Period 16.08716 days then, 16.08711 days now; radius 3.12 Earth radii then, 2.99 Earth radii now.
- TOI-7357.92: first published on 2026-12-21, [10.5281/zenodo.25480164](https://doi.org/10.5281/zenodo.25480164); measured again with the current program. Period 32.74835 days then, 32.74859 days now; radius 3.09 Earth radii then, 3.20 Earth radii now.

![Folded light and single transits of TOI-7357.91, period 16.08711 days](TOI-7357.91_transit.svg)

![Folded light and single transits of TOI-7357.92, period 32.74859 days](TOI-7357.92_transit.svg)

## Who found it

- In the lists I searched, TOI-7357.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.
- In the lists I searched, TOI-7357.92 was first listed by Edwards on 2026-11-14.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25480164](https://doi.org/10.5281/zenodo.25480164)).

## Why these pass as planets

- Public TESS light curves show 27 dips of TOI-7357.91 (16.08711 days) and 12 dips of TOI-7357.92 (32.74859 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.43 percent and 0.31 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7357_TIC-270494650.json](TOI-7357_TIC-270494650.json).
- Public light-curve file list: [TOI-7357_TIC-270494650_light-curve-files.csv](TOI-7357_TIC-270494650_light-curve-files.csv).
- Folded light and transit tables: [TOI-7357.91_transit_folded_light.csv](TOI-7357.91_transit_folded_light.csv) (the numbers of the picture), [TOI-7357.91_folded-light.csv](TOI-7357.91_folded-light.csv), [TOI-7357.91_transits.csv](TOI-7357.91_transits.csv), [TOI-7357.92_transit_folded_light.csv](TOI-7357.92_transit_folded_light.csv) (the numbers of the picture), [TOI-7357.92_folded-light.csv](TOI-7357.92_folded-light.csv), [TOI-7357.92_transits.csv](TOI-7357.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7357, TIC 270494650, Gaia DR3 and DR4 1696931927859080064, 2MASS J15250149+7228162, WISE J152501.47+722816.3.
- Alternate spellings: TOI7357, TIC-270494650, TIC270494650.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
