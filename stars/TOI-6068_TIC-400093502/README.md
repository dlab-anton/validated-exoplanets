# TOI-6068.01: a statistically validated planet, 3.2 Earth radii, 10.6684 days (TIC 400093502)

TOI-6068.01 is a statistically validated planet around TOI-6068 (TIC 400093502), 198 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6068.01 | 10.66843 | 3.21 | 1.9 % | 0.91 % | 0.53 % | validated |

![Folded light and single transits of TOI-6068.01, period 10.66843 days](TOI-6068.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6068.01 was first listed by TESS project on 2023-02-23.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 15 repeating dips of TOI-6068.01 every 10.66843 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6068.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the star varies, and the depth may depend on how many pixels are added up.
- TOI-6068.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6068.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-6068.01: false-positive probability 0.53 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6068_TIC-400093502.json](TOI-6068_TIC-400093502.json).
- Public light-curve file list: [TOI-6068_TIC-400093502_light-curve-files.csv](TOI-6068_TIC-400093502_light-curve-files.csv).
- Folded light and transit tables: [TOI-6068.01_transit_folded_light.csv](TOI-6068.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6068.01_folded-light.csv](TOI-6068.01_folded-light.csv), [TOI-6068.01_transits.csv](TOI-6068.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6068, TIC 400093502, Gaia DR3 and DR4 485983800178335872, 2MASS J05524869+7040274, WISE J055248.68+704026.9.
- Alternate spellings: TOI6068, TIC-400093502, TIC400093502.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
