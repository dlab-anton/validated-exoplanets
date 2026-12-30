# TOI-4190.01: a statistically validated planet, 2.1 Earth radii, 15.6063 days (TIC 65416038)

I first published TOI-4190.01 on 2026-12-17 ([10.5281/zenodo.25367634](https://doi.org/10.5281/zenodo.25367634), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4190.01 is a statistically validated planet around TOI-4190 (TIC 65416038), 121 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4190.01 | 15.60626 | 2.13 | 2.9 % | 0.72 % | 0.4 % | validated |

- TOI-4190.01: first published on 2026-12-17, [10.5281/zenodo.25367634](https://doi.org/10.5281/zenodo.25367634); measured again with the current program. Period 15.60627 days then, 15.60626 days now; radius 2.18 Earth radii then, 2.13 Earth radii now.

![Folded light and single transits of TOI-4190.01, period 15.60626 days](TOI-4190.01_transit.svg)

## Who found it

- TOI-4190.01 was first listed by TESS project on 2021-07-08.

Earlier work was searched on 2026-12-17, before the first publication on 2026-12-17 ([10.5281/zenodo.25367634](https://doi.org/10.5281/zenodo.25367634)).

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-4190.01 every 15.60626 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4190.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4190.01: false-positive probability 0.4 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.6 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/33e14eeeccda/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4190_TIC-65416038.json](TOI-4190_TIC-65416038.json).
- Public light-curve file list: [TOI-4190_TIC-65416038_light-curve-files.csv](TOI-4190_TIC-65416038_light-curve-files.csv).
- Folded light and transit tables: [TOI-4190.01_folded-light.csv](TOI-4190.01_folded-light.csv), [TOI-4190.01_transits.csv](TOI-4190.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/33e14eeeccda/src/astronomy/again.py) (`python3 ../../programs/33e14eeeccda/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/33e14eeeccda/src/astronomy/twice.py --odds .` (or [twice](../../programs/33e14eeeccda/tools/twice)).
- Star identifiers: TOI-4190, TIC 65416038, Gaia DR3 and DR4 5069375123813396736, 2MASS J02434177-2820371, WISE J024341.76-282037.9.
- Alternate spellings: TOI4190, TIC-65416038, TIC65416038.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
