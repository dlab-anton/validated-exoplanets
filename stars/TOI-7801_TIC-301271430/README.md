# TOI-7801.02: a statistically validated planet, 2.6 Earth radii, 8.2485 days (TIC 301271430)

I first published TOI-7801.02 on 2026-12-12 ([10.5281/zenodo.25133318](https://doi.org/10.5281/zenodo.25133318), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-7801.02 is a statistically validated planet around TOI-7801 (EPIC 246350267, TIC 301271430), 118 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7801.02 | 8.24852 | 2.58 | 1.6 % | 0.38 % | 0.2 % | validated |

- TOI-7801.02: first published on 2026-12-12, [10.5281/zenodo.25133318](https://doi.org/10.5281/zenodo.25133318); measured again with the current program. Period 8.24852 days then, 8.24852 days now; radius 2.46 Earth radii then, 2.58 Earth radii now.

![Folded light and single transits of TOI-7801.02, period 8.24852 days](TOI-7801.02_transit.svg)

## Who found it

- In the lists I searched, TOI-7801.02 was first listed by TESS project on 2026-06-04.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25133318](https://doi.org/10.5281/zenodo.25133318)).

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TOI-7801.02 every 8.24852 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.2 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7801.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7801.02: false-positive probability 0.2 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.5 sigma (`fpp_02.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7801_TIC-301271430.json](TOI-7801_TIC-301271430.json).
- Public light-curve file list: [TOI-7801_TIC-301271430_light-curve-files.csv](TOI-7801_TIC-301271430_light-curve-files.csv).
- Folded light and transit tables: [TOI-7801.02_transit_folded_light.csv](TOI-7801.02_transit_folded_light.csv) (the numbers of the picture), [TOI-7801.02_folded-light.csv](TOI-7801.02_folded-light.csv), [TOI-7801.02_transits.csv](TOI-7801.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7801, EPIC 246350267, TIC 301271430, Gaia DR3 and DR4 2643636006586827136, 2MASS J23251811-0204102.
- Alternate spellings: TOI7801, EPIC-246350267, EPIC246350267, TIC-301271430, TIC301271430.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
