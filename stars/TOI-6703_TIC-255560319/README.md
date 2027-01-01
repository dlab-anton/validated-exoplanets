# TOI-6703.01: a statistically validated planet, 2.8 Earth radii, 49.6148 days (TIC 255560319)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published TOI-6703.01 on 2026-12-19 ([10.5281/zenodo.25429010](https://doi.org/10.5281/zenodo.25429010), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-6703.01 is a statistically validated planet around TOI-6703 (TIC 255560319), 151 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6703.01 | 49.61485 | 2.84 | 0.017 % | 0.0046 % | 0.0021 % | validated |

- TOI-6703.01: first published on 2026-12-19, [10.5281/zenodo.25429010](https://doi.org/10.5281/zenodo.25429010); measured again with the current program. Period 49.61481 days then, 49.61485 days now; radius 3.16 Earth radii then, 2.84 Earth radii now.

![Folded light and single transits of TOI-6703.01, period 49.61485 days](TOI-6703.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6703.01 was first listed by TESS project on 2023-10-05.

Earlier work was searched on 2026-12-19, before the first publication on 2026-12-19 ([10.5281/zenodo.25429010](https://doi.org/10.5281/zenodo.25429010)).

## Why it passes as a planet

- Public TESS light curves show 11 repeating dips of TOI-6703.01 every 49.61485 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.0021 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Valizadegan et al. (2025, TESS sectors 1 to 65) gave TOI-6703.01 an ExoMiner score of 0.403 (below the 0.5 limit). A classifier score is not a false-positive probability. I also use 10 newer TESS sectors (7 to 11 transits, signal-to-noise ratio 7.9 to 9.4), pixel images excluding 7 neighbours, and Gaia companion limits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6703_TIC-255560319.json](TOI-6703_TIC-255560319.json).
- Public light-curve file list: [TOI-6703_TIC-255560319_light-curve-files.csv](TOI-6703_TIC-255560319_light-curve-files.csv).
- Folded light and transit tables: [TOI-6703.01_transit_folded_light.csv](TOI-6703.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6703.01_folded-light.csv](TOI-6703.01_folded-light.csv), [TOI-6703.01_transits.csv](TOI-6703.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6703, HD 45426, HIP 30465, TIC 255560319, Gaia DR3 and DR4 5499965145930001920.
- Alternate spellings: TOI6703, HD-45426, HD45426, HIP-30465, HIP30465, TIC-255560319.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
