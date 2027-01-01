# TOI-4774.01: a statistically validated planet, 4.9 Earth radii, 8.6001 days (TIC 148129139)

TOI-4774.01 is a statistically validated planet around TOI-4774 (TIC 148129139), 458 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4774.01 | 8.60011 | 4.91 | 2.2 % | 0.99 % | 0.6 % | validated |

![Folded light and single transits of TOI-4774.01, period 8.60011 days](TOI-4774.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4774.01 was first listed by TESS project on 2021-12-21.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TOI-4774.01 every 8.60011 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.6 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.2 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TOI-4774.01, [Collier and Derfer (2026)](https://auto-fpp.com/): odd and even transits seemed unequally deep.
- What I measure for TOI-4774.01: false-positive probability 0.6 percent, nearby false-positive probability 0 percent, on-target probability 0.9993, signal-to-noise 14.1 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4774_TIC-148129139.json](TOI-4774_TIC-148129139.json).
- Public light-curve file list: [TOI-4774_TIC-148129139_light-curve-files.csv](TOI-4774_TIC-148129139_light-curve-files.csv).
- Folded light and transit tables: [TOI-4774.01_transit_folded_light.csv](TOI-4774.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4774.01_folded-light.csv](TOI-4774.01_folded-light.csv), [TOI-4774.01_transits.csv](TOI-4774.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4774, TIC 148129139, Gaia DR3 and DR4 5569524099793294464, 2MASS J06424986-4124347, WISE J064249.87-412434.6.
- Alternate spellings: TOI4774, TIC-148129139, TIC148129139.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
