# TOI-6454.01: a statistically validated planet, 5.6 Earth radii, 22.5017 days (TIC 146413471)

TOI-6454.01 is a statistically validated planet around TOI-6454 (TIC 146413471), 181 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6454.01 | 22.50170 | 5.61 | 5.2 % | 1.4 % | 0.84 % | validated |

![Folded light and single transits of TOI-6454.01, period 22.50170 days](TOI-6454.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6454.01 was first listed by TESS project on 2023-05-03.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TOI-6454.01 every 22.50170 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 86 of 87 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.84 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.2 % and 1.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6454.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- What I measure for TOI-6454.01: false-positive probability 0.84 percent, nearby false-positive probability 0.00018 percent, on-target probability 0.9206, signal-to-noise 24.2 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6454_TIC-146413471.json](TOI-6454_TIC-146413471.json).
- Public light-curve file list: [TOI-6454_TIC-146413471_light-curve-files.csv](TOI-6454_TIC-146413471_light-curve-files.csv).
- Folded light and transit tables: [TOI-6454.01_transit_folded_light.csv](TOI-6454.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6454.01_folded-light.csv](TOI-6454.01_folded-light.csv), [TOI-6454.01_transits.csv](TOI-6454.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6454, TIC 146413471, Gaia DR3 and DR4 5644512339008750976, 2MASS J08153911-2958191, WISE J081539.12-295819.0.
- Alternate spellings: TOI6454, TIC-146413471, TIC146413471.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
