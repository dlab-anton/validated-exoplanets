# TOI-6257: 2 statistically validated planets, .01 (6.5452 days), .02 (3.0465 days) (TIC 237204346)

> Updated on 2026-12-30: added signal 01.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

I first published these 2 planets around TOI-6257 (TIC 237204346), 289 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-6257 (TIC 237204346), 289 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6257.01 | 6.54522 | 2.71 | 1.2 % | 0.41 % | 0.24 % | validated |
| TOI-6257.02 | 3.04648 | 2.18 | 2.7 % | 0.98 % | 0.56 % | validated |

- TOI-6257.01: first published on 2026-12-20, [10.5281/zenodo.25440297](https://doi.org/10.5281/zenodo.25440297); measured again with the current program. Period 6.54525 days then, 6.54522 days now; radius 2.67 Earth radii then, 2.71 Earth radii now.
- TOI-6257.02: first published on 2026-12-20, [10.5281/zenodo.25440297](https://doi.org/10.5281/zenodo.25440297); measured again with the current program. Period 3.04648 days then, 3.04648 days now; radius 2.13 Earth radii then, 2.18 Earth radii now.

![Folded light and single transits of TOI-6257.01, period 6.54522 days](TOI-6257.01_transit.svg)

![Folded light and single transits of TOI-6257.02, period 3.04648 days](TOI-6257.02_transit.svg)

## Who found it

- In the lists I searched, TOI-6257.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user spencer on 2022-01-29.
- In the lists I searched, TOI-6257.02 was first listed by ExoFOP user spencer on 2022-01-29.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29. Earlier work was searched on 2026-12-19, before the first publication on 2026-12-20 ([10.5281/zenodo.25440297](https://doi.org/10.5281/zenodo.25440297)).

## Why these pass as planets

- Public TESS light curves show 81 dips of TOI-6257.01 (6.54522 days) and 202 dips of TOI-6257.02 (3.04648 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.24 percent and 0.56 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (0.12 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .02: with public TRICERATOPS alone it would not pass (2.7 % and 0.15 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6257.02, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6257.02, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-6257.02, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): another star lies in the same pixel.
- TOI-6257.02, [Daniel (2026)](https://zenodo.org/records/25210788), [Mugrauer et al. (2025)](https://ui.adsabs.harvard.edu/abs/2025AN....34670005M): a second star moves with this one, and TESS sees both in one pixel.
- What I measure for TOI-6257.02: false-positive probability 0.56 percent, nearby false-positive probability 0 percent, on-target probability 0.9981, signal-to-noise 18.1 sigma (`fpp_02.json`). All rules hold, also those for the source of the light and the odds.
- TOI-6257.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-6257.01: false-positive probability 0.24 percent, nearby false-positive probability 0 percent, on-target probability 0.9989, signal-to-noise 19.3 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6257_TIC-237204346.json](TOI-6257_TIC-237204346.json).
- Public light-curve file list: [TOI-6257_TIC-237204346_light-curve-files.csv](TOI-6257_TIC-237204346_light-curve-files.csv).
- Folded light and transit tables: [TOI-6257.01_transit_folded_light.csv](TOI-6257.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6257.01_folded-light.csv](TOI-6257.01_folded-light.csv), [TOI-6257.01_transits.csv](TOI-6257.01_transits.csv), [TOI-6257.02_transit_folded_light.csv](TOI-6257.02_transit_folded_light.csv) (the numbers of the picture), [TOI-6257.02_folded-light.csv](TOI-6257.02_folded-light.csv), [TOI-6257.02_transits.csv](TOI-6257.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6257, TIC 237204346, Gaia DR3 and DR4 2289861989958240384, 2MASS J19331754+7655176, WISE J193317.59+765517.9.
- Alternate spellings: TOI6257, TIC-237204346, TIC237204346.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
