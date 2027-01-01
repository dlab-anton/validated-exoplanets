# TOI-6908.01: a statistically validated planet, 4.7 Earth radii, 3.7120 days (TIC 197039766)

TOI-6908.01 is a statistically validated planet around TOI-6908 (TIC 197039766), 263 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6908.01 | 3.71199 | 4.71 | 1.9 % | 0.44 % | 0.22 % | validated |

![Folded light and single transits of TOI-6908.01, period 3.71199 days](TOI-6908.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6908.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 15 repeating dips of TOI-6908.01 every 3.71199 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 28 of 30 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 % and 0.71 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-6908.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-6908.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-6908.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6908.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-6908.01, [Semedo (2026)](https://zenodo.org/records/25430916): the star is brighter than its colour suggests, as two equal stars would be.
- TOI-6908.01, [lost-transits](https://zenodo.org/records/25645510): the dips do not keep an even beat, and a weak second dip may exist half an orbit later.
- TOI-6908.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-6908.01: false-positive probability 0.22 percent, nearby false-positive probability 6.2e-06 percent, on-target probability 0.0757, signal-to-noise 18.3 sigma (`fpp_01.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6908_TIC-197039766.json](TOI-6908_TIC-197039766.json).
- Public light-curve file list: [TOI-6908_TIC-197039766_light-curve-files.csv](TOI-6908_TIC-197039766_light-curve-files.csv).
- Folded light and transit tables: [TOI-6908.01_transit_folded_light.csv](TOI-6908.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6908.01_folded-light.csv](TOI-6908.01_folded-light.csv), [TOI-6908.01_transits.csv](TOI-6908.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6908, TIC 197039766, Gaia DR3 and DR4 954872110092930304, Gaia DR3 954872114388739840, 2MASS J06224549+3635533.
- Alternate spellings: TOI6908, TIC-197039766, TIC197039766.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
