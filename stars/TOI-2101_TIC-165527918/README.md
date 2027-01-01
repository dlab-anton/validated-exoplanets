# TOI-2101.01: a statistically validated planet, 2.5 Earth radii, 9.0753 days (TIC 165527918)

I first published TOI-2101.01 on 2026-12-17 ([10.5281/zenodo.25322312](https://doi.org/10.5281/zenodo.25322312), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-2101.01 is a statistically validated planet around TOI-2101 (TIC 165527918), 177 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2101.01 | 9.07530 | 2.45 | 2.4 % | 0.75 % | 0.35 % | validated |

- TOI-2101.01: first published on 2026-12-17, [10.5281/zenodo.25322312](https://doi.org/10.5281/zenodo.25322312); measured again with the current program. Period 9.07530 days then, 9.07530 days now; radius 2.47 Earth radii then, 2.45 Earth radii now.

![Folded light and single transits of TOI-2101.01, period 9.07530 days](TOI-2101.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2101.01 was first listed by TESS project on 2020-07-15.

Earlier work was searched on 2026-12-17, before the first publication on 2026-12-17 ([10.5281/zenodo.25322312](https://doi.org/10.5281/zenodo.25322312)).

## Why it passes as a planet

- Public TESS light curves show 70 repeating dips of TOI-2101.01 every 9.07530 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2101.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-2101.01: false-positive probability 0.35 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 28.1 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2101_TIC-165527918.json](TOI-2101_TIC-165527918.json).
- Public light-curve file list: [TOI-2101_TIC-165527918_light-curve-files.csv](TOI-2101_TIC-165527918_light-curve-files.csv).
- Folded light and transit tables: [TOI-2101.01_transit_folded_light.csv](TOI-2101.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2101.01_folded-light.csv](TOI-2101.01_folded-light.csv), [TOI-2101.01_transits.csv](TOI-2101.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2101, TIC 165527918, Gaia DR3 and DR4 1416938611786587776, 2MASS J17443207+5405281, WISE J174432.08+540527.6.
- Alternate spellings: TOI2101, TIC-165527918, TIC165527918.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
