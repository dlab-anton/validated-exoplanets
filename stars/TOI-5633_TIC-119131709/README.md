# TOI-5633.01: a statistically validated planet, 6.5 Earth radii, 5.7623 days (TIC 119131709)

TOI-5633.01 is a statistically validated planet around TOI-5633 (EPIC 251544653, TIC 119131709), 266 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5633.01 | 5.76232 | 6.48 | 1.4 % | 0.51 % | 0.24 % | validated |

![Folded light and single transits of TOI-5633.01, period 5.76232 days](TOI-5633.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5633.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user hocevar on 2022-05-19.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TOI-5633.01 every 5.76232 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.24 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-5633.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the period could be half as long.
- TOI-5633.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- What I measure for TOI-5633.01: false-positive probability 0.24 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 24.9 sigma (`fpp_01.json`). All rules hold, also those for the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5633_TIC-119131709.json](TOI-5633_TIC-119131709.json).
- Public light-curve file list: [TOI-5633_TIC-119131709_light-curve-files.csv](TOI-5633_TIC-119131709_light-curve-files.csv).
- Folded light and transit tables: [TOI-5633.01_transit_folded_light.csv](TOI-5633.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5633.01_folded-light.csv](TOI-5633.01_folded-light.csv), [TOI-5633.01_transits.csv](TOI-5633.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5633, EPIC 251544653, TIC 119131709, Gaia DR3 and DR4 3657702970860620416, 2MASS J13590098-0230486.
- Alternate spellings: TOI5633, EPIC-251544653, EPIC251544653, TIC-119131709, TIC119131709.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
