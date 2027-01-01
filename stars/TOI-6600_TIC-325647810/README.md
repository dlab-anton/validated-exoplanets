# TOI-6600.01: a statistically validated planet, 4.3 Earth radii, 3.8030 days (TIC 325647810)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-6600.01 is a statistically validated planet around TOI-6600 (TIC 325647810), 175 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6600.01 | 3.80304 | 4.34 | 1.4 % | 0.45 % | 0.23 % | validated |

![Folded light and single transits of TOI-6600.01, period 3.80304 days](TOI-6600.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6600.01 was first listed by TESS project on 2023-08-15.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 40 repeating dips of TOI-6600.01 every 3.80304 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 254 of 255 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TOI-6600.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-6600.01, [Hunt v2](https://zenodo.org/records/24571362): the centre of the light seemed to move away from the star.
- TOI-6600.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-6600.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6600.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-6600.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-6600.01, [transit-trials](https://github.com/derek/transit-trials), [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 33 arcseconds away moves with this one.
- What I measure for TOI-6600.01: false-positive probability 0.23 percent, nearby false-positive probability 1.1e-65 percent, on-target probability 0.8830, signal-to-noise 32.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6600_TIC-325647810.json](TOI-6600_TIC-325647810.json).
- Public light-curve file list: [TOI-6600_TIC-325647810_light-curve-files.csv](TOI-6600_TIC-325647810_light-curve-files.csv).
- Folded light and transit tables: [TOI-6600.01_transit_folded_light.csv](TOI-6600.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6600.01_folded-light.csv](TOI-6600.01_folded-light.csv), [TOI-6600.01_transits.csv](TOI-6600.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6600, TIC 325647810, Gaia DR3 and DR4 5855554937320535424, 2MASS J12294609-6939068, WISE J122946.08-693906.6.
- Alternate spellings: TOI6600, TIC-325647810, TIC325647810.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
