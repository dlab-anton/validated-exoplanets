# TOI-2037: 2 statistically validated planets, .01 (11.1518 days), .02 (5.5471 days) (TIC 405559035)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published these 2 planets around TOI-2037 (TIC 405559035), 262 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-2037 (TIC 405559035), 262 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2037.01 | 11.15177 | 3.25 | 1.1 % | 0.42 % | 0.23 % | validated |
| TOI-2037.02 | 5.54706 | 2.93 | 0.79 % | 0.29 % | 0.13 % | validated |

- TOI-2037.01: first published on 2026-12-13, [10.5281/zenodo.25157012](https://doi.org/10.5281/zenodo.25157012); measured again with the current program. Period 11.15162 days then, 11.15177 days now; radius 3.07 Earth radii then, 3.25 Earth radii now.
- TOI-2037.02: first published on 2026-12-13, [10.5281/zenodo.25157012](https://doi.org/10.5281/zenodo.25157012); measured again with the current program. Period 5.54710 days then, 5.54706 days now; radius 3.05 Earth radii then, 2.93 Earth radii now.

![Folded light and single transits of TOI-2037.01, period 11.15177 days](TOI-2037.01_transit.svg)

![Folded light and single transits of TOI-2037.02, period 5.54706 days](TOI-2037.02_transit.svg)

## Who found it

- In the lists I searched, TOI-2037.01 was first listed by TESS project on 2020-06-19.
- In the lists I searched, TOI-2037.02 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user munavarhussain on 2023-12-02.

Earlier work was searched on 2026-12-13, before the first publication on 2026-12-13 ([10.5281/zenodo.25157012](https://doi.org/10.5281/zenodo.25157012)).

## Why these pass as planets

- Public TESS light curves show 16 dips of TOI-2037.01 (11.15177 days) and 31 dips of TOI-2037.02 (5.54706 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent and 0.13 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Valizadegan et al. (2025, TESS sectors 14 to 55) gave TOI-2037.01 an ExoMiner score of 0.488 (below the 0.5 limit). A classifier score is not a false-positive probability. I also use 2 newer TESS sectors (13 to 16 transits, signal-to-noise ratio 7.7 to 15.1), pixel images excluding 3 neighbours, and Gaia companion limits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2037_TIC-405559035.json](TOI-2037_TIC-405559035.json).
- Public light-curve file list: [TOI-2037_TIC-405559035_light-curve-files.csv](TOI-2037_TIC-405559035_light-curve-files.csv).
- Folded light and transit tables: [TOI-2037.01_transit_folded_light.csv](TOI-2037.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2037.01_folded-light.csv](TOI-2037.01_folded-light.csv), [TOI-2037.01_transits.csv](TOI-2037.01_transits.csv), [TOI-2037.02_transit_folded_light.csv](TOI-2037.02_transit_folded_light.csv) (the numbers of the picture), [TOI-2037.02_folded-light.csv](TOI-2037.02_folded-light.csv), [TOI-2037.02_transits.csv](TOI-2037.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2037, TIC 405559035, Gaia DR3 and DR4 1598133725701738112, 2MASS J15392673+5509129, WISE J153926.71+550912.7.
- Alternate spellings: TOI2037, TIC-405559035, TIC405559035.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
