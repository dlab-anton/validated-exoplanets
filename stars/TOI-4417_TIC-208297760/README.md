# TOI-4417.01: a statistically validated planet, 3.0 Earth radii, 5.2575 days (TIC 208297760)

I first published TOI-4417.01 on 2026-12-18 ([10.5281/zenodo.25399022](https://doi.org/10.5281/zenodo.25399022), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4417.01 is a statistically validated planet around TOI-4417 (TIC 208297760), 57 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4417.01 | 5.25746 | 2.95 | 0.41 % | 0.053 % | 0.04 % | validated |

- TOI-4417.01: first published on 2026-12-18, [10.5281/zenodo.25399022](https://doi.org/10.5281/zenodo.25399022); measured again with the current program. Period 5.25746 days then, 5.25746 days now; radius 3.06 Earth radii then, 2.95 Earth radii now.

![Folded light and single transits of TOI-4417.01, period 5.25746 days](TOI-4417.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4417.01 was first listed by TESS project on 2021-08-27.

Earlier work was searched on 2026-12-18, before the first publication on 2026-12-18 ([10.5281/zenodo.25399022](https://doi.org/10.5281/zenodo.25399022)).

## Why it passes as a planet

- Public TESS light curves show 25 repeating dips of TOI-4417.01 every 5.25746 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 1099 of 1100 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.04 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- For TOI-4417.01, [Zenodo 24485272](https://zenodo.org/records/24485272) (2026-11-23) noted: an exploratory stability run marked it as weakened and not validated. My record finds a false-positive probability of 0.04 percent, zero nearby share, odd-even 0.3 sigma, and phase 0.5 depth 14 parts per million.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4417_TIC-208297760.json](TOI-4417_TIC-208297760.json).
- Public light-curve file list: [TOI-4417_TIC-208297760_light-curve-files.csv](TOI-4417_TIC-208297760_light-curve-files.csv).
- Folded light and transit tables: [TOI-4417.01_transit_folded_light.csv](TOI-4417.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4417.01_folded-light.csv](TOI-4417.01_folded-light.csv), [TOI-4417.01_transits.csv](TOI-4417.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4417, HD 146243, TIC 208297760, Gaia DR3 5932195570755568000, Gaia DR3 and DR4 5932195570795892352.
- Alternate spellings: TOI4417, HD-146243, HD146243, TIC-208297760, TIC208297760.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
