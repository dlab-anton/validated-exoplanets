# TOI-5117.01: a statistically validated planet, 4.0 Earth radii, 11.6984 days (TIC 26469462)

TOI-5117.01 is a statistically validated planet around TOI-5117 (TIC 26469462), 218 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5117.01 | 11.69836 | 4.03 | 1.7 % | 0.68 % | 0.35 % | validated |

![Folded light and single transits of TOI-5117.01, period 11.69836 days](TOI-5117.01_transit.svg)

## Who found it

- TOI-5117.01 was first listed by TESS project on 2022-01-25.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TOI-5117.01 every 11.69836 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5117.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-5117.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-5117.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5117.01: false-positive probability 0.35 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 15.9 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/290daa199ebe/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5117_TIC-26469462.json](TOI-5117_TIC-26469462.json).
- Public light-curve file list: [TOI-5117_TIC-26469462_light-curve-files.csv](TOI-5117_TIC-26469462_light-curve-files.csv).
- Folded light and transit tables: [TOI-5117.01_folded-light.csv](TOI-5117.01_folded-light.csv), [TOI-5117.01_transits.csv](TOI-5117.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/290daa199ebe/src/astronomy/again.py) (`python3 ../../programs/290daa199ebe/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/290daa199ebe/src/astronomy/twice.py --odds .` (or [twice](../../programs/290daa199ebe/tools/twice)).
- Star identifiers: TOI-5117, TIC 26469462, Gaia DR3 and DR4 3167654864610847488, 2MASS J07110310+1456514, WISE J071103.08+145651.1.
- Alternate spellings: TOI5117, TIC-26469462, TIC26469462.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
