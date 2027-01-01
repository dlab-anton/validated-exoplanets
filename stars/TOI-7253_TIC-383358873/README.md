# TOI-7253.01: a statistically validated planet, 5.1 Earth radii, 5.4241 days (TIC 383358873)

TOI-7253.01 is a statistically validated planet around TOI-7253 (TIC 383358873), 274 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7253.01 | 5.42410 | 5.12 | 3.1 % | 1.1 % | 0.62 % | validated |

![Folded light and single transits of TOI-7253.01, period 5.42410 days](TOI-7253.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7253.01 was first listed by the TESS project on 2025-03-06 (UTC); newly validated here. Also listed by Lafarga and co-authors in Zenodo record 19661443, 2026-04-20 (UTC); Zenodo record 25446210, 2026-12-20 (UTC); Zenodo record 25446286, 2026-12-20 (UTC).

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TOI-7253.01 every 5.42410 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.62 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 10 percent, so TOI-7253.01 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.1 % and 0.47 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7253.01, [work](<https://zenodo.org/records/25446210>): “7253.01 383358873 PC 311.71658 8.87293 11.77 5.4241 2.49 2519.0 2 4.65 2 10.91 0.4085 0.3449 1.016 0.6396 0.7164 0.579 3.39 1750147431650748288 1750147431650748928 13.20 4.71 0.209 0.3900 NON_VARIABLE -0.84 0 1.02 1 Tier-2: Ambiguous”. ([source](record/finding_sources.json))
- TOI-7253.01, [work](<https://zenodo.org/records/25446286>): “7253.01 383358873 PC 311.71658 8.87293 11.77 5.4241 2.49 2519.0 2 4.65 2 10.91 0.4085 0.3449 1.016 0.6396 0.7164 0.579 3.39 1750147431650748288 1750147431650748928 13.20 4.71 0.209 0.3900 NON_VARIABLE -0.84 0 1.02 1 Tier-2: Ambiguous”. ([source](record/finding_sources.json))
- TOI-7253.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.0659, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-7253.01: chance of another cause 0.62%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-7253.01 — 14 more findings (7 works) could count against it: the chance of another cause and neighbouring stars. My own measurements answer each one. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7253_TIC-383358873.json](TOI-7253_TIC-383358873.json).
- Public light-curve file list: [TOI-7253_TIC-383358873_light-curve-files.csv](TOI-7253_TIC-383358873_light-curve-files.csv).
- Folded light and transit tables: [TOI-7253.01_transit_folded_light.csv](TOI-7253.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7253.01_folded-light.csv](TOI-7253.01_folded-light.csv), [TOI-7253.01_transits.csv](TOI-7253.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7253, TIC 383358873, Gaia DR3 and DR4 1750147431650748288, 2MASS J20465196+0852230, WISE J204651.97+085222.8.
- Alternate spellings: TOI7253, TIC-383358873, TIC383358873.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
