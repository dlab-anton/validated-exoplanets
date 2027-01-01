# TOI-4649.01: a statistically validated planet, 2.6 Earth radii, 15.0758 days (TIC 404713783)

> Updated on 2027-01-01: corrected who first listed the signal.

I first published TOI-4649.01 on 2026-12-14 ([10.5281/zenodo.25214050](https://doi.org/10.5281/zenodo.25214050), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4649.01 is a statistically validated planet around TOI-4649 (TIC 404713783), 147 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4649.01 | 15.07584 | 2.55 | 1.7 % | 0.49 % | 0.26 % | validated |

- TOI-4649.01: first published on 2026-12-14, [10.5281/zenodo.25214050](https://doi.org/10.5281/zenodo.25214050); measured again with the current program. Period 15.07579 days then, 15.07584 days now; radius 2.56 Earth radii then, 2.55 Earth radii now.

![Folded light and single transits of TOI-4649.01, period 15.07584 days](TOI-4649.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4649.01 was first listed by apalsikar on Zooniverse on 2021-10-27 (UTC, https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/2112/2186298?comment=3598597); validated here again. Also listed by TESS project, 2021-12-03 (UTC); Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). The TESS mission's own signal search detected the signal too.

Earlier work was searched on 2026-12-14, before the first publication on 2026-12-14 ([10.5281/zenodo.25214050](https://doi.org/10.5281/zenodo.25214050)).

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TOI-4649.01 every 15.07584 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.26 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4649_TIC-404713783.json](TOI-4649_TIC-404713783.json).
- Public light-curve file list: [TOI-4649_TIC-404713783_light-curve-files.csv](TOI-4649_TIC-404713783_light-curve-files.csv).
- Folded light and transit tables: [TOI-4649.01_transit_folded_light.csv](TOI-4649.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4649.01_folded-light.csv](TOI-4649.01_folded-light.csv), [TOI-4649.01_transits.csv](TOI-4649.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4649, TIC 404713783, Gaia DR3 and DR4 90684665337890560, 2MASS J01594950+1620481, WISE J015949.54+162048.0.
- Alternate spellings: TOI4649, TIC-404713783, TIC404713783.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
