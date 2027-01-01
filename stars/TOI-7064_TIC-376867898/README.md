# TOI-7064.01: a statistically validated planet, 2.4 Earth radii, 61.5563 days (TIC 376867898)

TOI-7064.01 is a statistically validated planet around TOI-7064 (TIC 376867898), 143 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7064.01 | 61.55634 | 2.42 | 6.5 % | 1.8 % | 0.87 % | validated |

![Folded light and single transits of TOI-7064.01, period 61.55634 days](TOI-7064.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7064.01 was first listed by the TESS project on 2024-10-24 (UTC); newly validated here. The TESS mission's own signal search detected the signal too.

A search of 43 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TOI-7064.01 every 61.55634 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.87 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.5 % and 0.29 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-7064.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-7064.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.1202, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-7064.01: chance of another cause 0.8725%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-7064.01 — 5 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7064_TIC-376867898.json](TOI-7064_TIC-376867898.json).
- Public light-curve file list: [TOI-7064_TIC-376867898_light-curve-files.csv](TOI-7064_TIC-376867898_light-curve-files.csv).
- Folded light and transit tables: [TOI-7064.01_transit_folded_light.csv](TOI-7064.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7064.01_folded-light.csv](TOI-7064.01_folded-light.csv), [TOI-7064.01_transits.csv](TOI-7064.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7064, HD 170576, TIC 376867898, Gaia DR3 and DR4 2259834671000899072, 2MASS J18242519+6905524.
- Alternate spellings: TOI7064, HD-170576, HD170576, TIC-376867898, TIC376867898.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
