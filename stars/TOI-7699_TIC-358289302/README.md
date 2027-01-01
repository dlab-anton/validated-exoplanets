# TOI-7699.01: a statistically validated planet, 7.4 Earth radii, 27.4721 days (TIC 358289302)

TOI-7699.01 is a statistically validated planet around TOI-7699 (TIC 358289302), 415 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7699.01 | 27.47213 | 7.40 | 0.88 % | 0.39 % | 0.23 % | validated |

![Folded light and single transits of TOI-7699.01, period 27.47213 days](TOI-7699.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7699.01 was first listed by TESS project on 2026-03-05.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TOI-7699.01 every 27.47213 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-7699.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7699.01, [lost-transits](https://zenodo.org/records/25645510): turned upside down, the light shows transit-like dips reaching 6.5 times the noise.
- What I measure for TOI-7699.01: false-positive probability 0.23 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 38.2 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7699_TIC-358289302.json](TOI-7699_TIC-358289302.json).
- Public light-curve file list: [TOI-7699_TIC-358289302_light-curve-files.csv](TOI-7699_TIC-358289302_light-curve-files.csv).
- Folded light and transit tables: [TOI-7699.01_transit_folded_light.csv](TOI-7699.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7699.01_folded-light.csv](TOI-7699.01_folded-light.csv), [TOI-7699.01_transits.csv](TOI-7699.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7699, TIC 358289302, Gaia DR3 and DR4 4682409565559685888, 2MASS J04084236-5735411, WISE J040842.37-573540.7.
- Alternate spellings: TOI7699, TIC-358289302, TIC358289302.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
