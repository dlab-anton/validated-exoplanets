# TOI-6243.01: a statistically validated planet, 2.9 Earth radii, 3.5653 days (TIC 276250096)

TOI-6243.01 is a statistically validated planet around TOI-6243 (TIC 276250096), 179 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6243.01 | 3.56532 | 2.95 | 1.2 % | 0.39 % | 0.21 % | validated |

![Folded light and single transits of TOI-6243.01, period 3.56532 days](TOI-6243.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6243.01 was first listed by TESS project on 2023-04-03.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 38 repeating dips of TOI-6243.01 every 3.56532 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 96 of 100 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.21 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (0.13 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-6243.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): the box search finds the signal only weakly.
- TOI-6243.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6243.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-6243.01, [TESS candidates and Gaia's eclipsing pairs](https://zenodo.org/records/24857121): a pair of stars that eclipse each other lies 125 arcseconds away.
- TOI-6243.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TOI-6243.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-6243.01: false-positive probability 0.21 percent, nearby false-positive probability 6e-05 percent, on-target probability 0.9133, signal-to-noise 15.9 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6243_TIC-276250096.json](TOI-6243_TIC-276250096.json).
- Public light-curve file list: [TOI-6243_TIC-276250096_light-curve-files.csv](TOI-6243_TIC-276250096_light-curve-files.csv).
- Folded light and transit tables: [TOI-6243.01_transit_folded_light.csv](TOI-6243.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6243.01_folded-light.csv](TOI-6243.01_folded-light.csv), [TOI-6243.01_transits.csv](TOI-6243.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6243, TIC 276250096, Gaia DR3 and DR4 2173797783064189440, 2MASS J21562133+5427585, WISE J215621.38+542758.5.
- Alternate spellings: TOI6243, TIC-276250096, TIC276250096.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
