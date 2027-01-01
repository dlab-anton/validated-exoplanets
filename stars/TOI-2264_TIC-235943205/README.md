# TOI-2264.01: a statistically validated planet, 4.6 Earth radii, 121.3346 days (TIC 235943205)

TOI-2264.01 is a statistically validated planet around TOI-2264 (TIC 235943205), 188 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2264.01 | 121.33455 | 4.59 | 2.4 % | 1.2 % | 0.92 % | validated |

![Folded light and single transits of TOI-2264.01, period 121.33455 days](TOI-2264.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2264.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user eisner on 2020-03-06 (UTC); newly validated here. Also listed by TESS project, 2020-09-30 (UTC). The TESS mission's own signal search detected the signal too.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TOI-2264.01 every 121.33455 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.92 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2264.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.1154, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-2264.01: chance of another cause 0.9181%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-2264.01 — 2 more findings (2 works) could count against it: the chance of another cause and the shape of the dip. My own measurements answer each one. Difference between odd and even dips 0.225 sigma, below my limit of 3 sigma. Strongest second dip 4.916 sigma. 8 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2264_TIC-235943205.json](TOI-2264_TIC-235943205.json).
- Public light-curve file list: [TOI-2264_TIC-235943205_light-curve-files.csv](TOI-2264_TIC-235943205_light-curve-files.csv).
- Folded light and transit tables: [TOI-2264.01_transit_folded_light.csv](TOI-2264.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2264.01_folded-light.csv](TOI-2264.01_folded-light.csv), [TOI-2264.01_transits.csv](TOI-2264.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2264, TIC 235943205, Gaia DR3 2291700132879691392, Gaia DR4 2291700132882231552, 2MASS J19434260+7843337.
- Alternate spellings: TOI2264, TIC-235943205, TIC235943205.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
