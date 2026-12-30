# TOI-1812.03: a statistically validated planet, 4.8 Earth radii, 48.3291 days (TIC 207425167)

TOI-1812.03 is a statistically validated planet around TOI-1812 (TIC 207425167), 173 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1812.03 | 48.32905 | 4.80 | 1.4 % | 0.43 % | 0.24 % | validated |

![Folded light and single transits of TOI-1812.03, period 48.32905 days](TOI-1812.03_transit.svg)

## Who found it

- TOI-1812.03 was first listed by TESS project on 2020-04-17.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TOI-1812.03 every 48.32905 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.24 percent. All 22 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-1812.03, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-1812.03, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-1812.03: false-positive probability 0.24 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 36.1 sigma (`fpp_03.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/a1a6b6ba93c0/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1812_TIC-207425167.json](TOI-1812_TIC-207425167.json).
- Public light-curve file list: [TOI-1812_TIC-207425167_light-curve-files.csv](TOI-1812_TIC-207425167_light-curve-files.csv).
- Folded light and transit tables: [TOI-1812.03_folded-light.csv](TOI-1812.03_folded-light.csv), [TOI-1812.03_transits.csv](TOI-1812.03_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/a1a6b6ba93c0/src/astronomy/again.py) (`python3 ../../programs/a1a6b6ba93c0/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/a1a6b6ba93c0/src/astronomy/twice.py --odds .` (or [twice](../../programs/a1a6b6ba93c0/tools/twice)).
- Star identifiers: TOI-1812, TIC 207425167, Gaia DR3 and DR4 1623130061703102592, 2MASS J16105946+5817404, WISE J161059.48+581740.4.
- Alternate spellings: TOI1812, TIC-207425167, TIC207425167.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
