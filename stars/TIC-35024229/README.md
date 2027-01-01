# TIC 35024229.91: a statistically validated planet, 1.8 Earth radii, 3.8104 days

TIC 35024229.91 is a statistically validated planet around TIC 35024229, 83 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 35024229.91 | 3.81041 | 1.75 | 4.5 % | 0.73 % | 0.47 % | validated |

![Folded light and single transits of TIC 35024229.91, period 3.81041 days](TIC-35024229.91_transit.svg)

## Who found it

- In the lists I searched, TIC 35024229.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08 (UTC); newly validated here. Also listed by AClaybrook/tess-planet-candidates on GitHub, 2026-11-30 (UTC); Claybrook in Zenodo record 25560509, 2026-12-23 (UTC); Claybrook in Zenodo record 25648885, exact date unknown.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 39 repeating dips of TIC 35024229.91 every 3.81041 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.5 % and 1.1 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 35024229.91, [Claybrook (2026)](<https://zenodo.org/records/25737370>): chance of another cause 0.04517, above my limit of 0.015. ([source](record/finding_sources.json))
- TIC 35024229.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/planet_candidates.csv>): chance of another cause 0.04517, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TIC 35024229.91: chance of another cause 0.4716%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TIC 35024229.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/candidates.json>): chance of another cause 0.04517, above my limit of 0.015. `nfpp` = 0.009133 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))

TIC 35024229.91 — 3 more findings (2 works) could count against it: the chance of another cause, neighbouring stars and a companion. My own measurements answer each one. Gaia motion error for one star 1.026, below my limit of 1.4. No individual speeds in the record. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-35024229.json](TIC-35024229.json).
- Public light-curve file list: [TIC-35024229_light-curve-files.csv](TIC-35024229_light-curve-files.csv).
- Folded light and transit tables: [TIC-35024229.91_transit_folded_light.csv](TIC-35024229.91_transit_folded_light.csv) (the numbers of the picture), [TIC-35024229.91_folded-light.csv](TIC-35024229.91_folded-light.csv), [TIC-35024229.91_transits.csv](TIC-35024229.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 35024229, Gaia DR3 and DR4 121863516567324800, 2MASS J03134781+2856093, WISE J031347.86+285608.2, APASS 47667053.
- Alternate spellings: TIC-35024229, TIC35024229.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
