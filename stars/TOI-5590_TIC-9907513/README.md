# TOI-5590.01: a statistically validated planet, 2.3 Earth radii, 1.2750 days (TIC 9907513)

TOI-5590.01 is a statistically validated planet around TOI-5590 (TIC 9907513), 137 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5590.01 | 1.27499 | 2.30 | 6.4 % | 1.6 % | 0.79 % | validated |

![Folded light and single transits of TOI-5590.01, period 1.27499 days](TOI-5590.01_transit.svg)

## Who found it

- TOI-5590.01 was reported earlier by the Exoplanet Follow-up Observing Program (ExoFOP) user spencer (2021) and TESS project (date unknown). The order of the reports is unknown.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 47 repeating dips of TOI-5590.01 every 1.27499 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.79 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.4 % and 1.47 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-5590.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-5590.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.2559, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-5590.01: chance of another cause 0.7907%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-5590.01 — 2 more findings (2 works) could count against it: the chance of another cause and the strength of the signal. My own measurements answer each one. Signal above the noise 9.577 sigma, above my limit of 7 sigma. 2 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/97cce6141658/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5590_TIC-9907513.json](TOI-5590_TIC-9907513.json).
- Public light-curve file list: [TOI-5590_TIC-9907513_light-curve-files.csv](TOI-5590_TIC-9907513_light-curve-files.csv).
- Folded light and transit tables: [TOI-5590.01_folded-light.csv](TOI-5590.01_folded-light.csv), [TOI-5590.01_transits.csv](TOI-5590.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/97cce6141658/src/astronomy/again.py) (`python3 ../../programs/97cce6141658/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/97cce6141658/src/astronomy/twice.py --odds .` (or [twice](../../programs/97cce6141658/tools/twice)).
- Star identifiers: TOI-5590, TIC 9907513, Gaia DR3 and DR4 899665979155524992, 2MASS J07224555+3740037, WISE J072245.52+374003.2.
- Alternate spellings: TOI5590, TIC-9907513, TIC9907513.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-01: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
