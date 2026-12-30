# TOI-2075.01: a statistically validated planet, 2.2 Earth radii, 4.7982 days (TIC 23814735)

TOI-2075.01 is a statistically validated planet around TOI-2075 (TIC 23814735), 74 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2075.01 | 4.79818 | 2.21 | 2.9 % | 0.52 % | 0.34 % | validated |

![Folded light and single transits of TOI-2075.01, period 4.79818 days](TOI-2075.01_transit.svg)

## Who found it

- TOI-2075.01 was first listed by TESS project on 2020-07-15.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TOI-2075.01 every 4.79818 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.34 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2075.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the signal is weak.
- TOI-2075.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-2075.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-2075.01: false-positive probability 0.34 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.5 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/a1a6b6ba93c0/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2075_TIC-23814735.json](TOI-2075_TIC-23814735.json).
- Public light-curve file list: [TOI-2075_TIC-23814735_light-curve-files.csv](TOI-2075_TIC-23814735_light-curve-files.csv).
- Folded light and transit tables: [TOI-2075.01_folded-light.csv](TOI-2075.01_folded-light.csv), [TOI-2075.01_transits.csv](TOI-2075.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/a1a6b6ba93c0/src/astronomy/again.py) (`python3 ../../programs/a1a6b6ba93c0/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/a1a6b6ba93c0/src/astronomy/twice.py --odds .` (or [twice](../../programs/a1a6b6ba93c0/tools/twice)).
- Star identifiers: TOI-2075, TIC 23814735, Gaia DR3 and DR4 1495984598651943296, 2MASS J14001066+3842209, WISE J140010.69+384220.5.
- Alternate spellings: TOI2075, TIC-23814735, TIC23814735.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
