# TOI-6899.01: a statistically validated planet, 1.2 Earth radii, 2.8626 days (TIC 139879080)

TOI-6899.01 is a statistically validated planet around TOI-6899 (TIC 139879080), 90 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6899.01 | 2.86263 | 1.18 | 6 % | 1.4 % | 0.81 % | validated |

![Folded light and single transits of TOI-6899.01, period 2.86263 days](TOI-6899.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6899.01 was first listed by the TESS project on 2024-02-15. The TESS mission's own signal search detected the signal too.

A search of 40 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public TESS light curves show 57 repeating dips of TOI-6899.01 every 2.86263 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 9 of 10 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.81 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TOI-6899.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.222, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-6899.01: chance of another cause 0.8084%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-6899.01 — 11 more findings (10 works) could count against it: the chance of another cause and the place of the dip. My own measurements answer each one. Shift in the pixel image 0.5483 arcseconds. Chance the dip is on this star 0.9812, below the threshold for a clear location (about 0.9933). 1 more lists it or says less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6899_TIC-139879080.json](TOI-6899_TIC-139879080.json).
- Public light-curve file list: [TOI-6899_TIC-139879080_light-curve-files.csv](TOI-6899_TIC-139879080_light-curve-files.csv).
- Folded light and transit tables: [TOI-6899.01_transit_folded_light.csv](TOI-6899.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6899.01_folded-light.csv](TOI-6899.01_folded-light.csv), [TOI-6899.01_transits.csv](TOI-6899.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6899, HD 206716, TIC 139879080, Gaia DR3 and DR4 6558675443385645952, 2MASS J21453145-5133525.
- Alternate spellings: TOI6899, HD-206716, HD206716, TIC-139879080, TIC139879080.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
