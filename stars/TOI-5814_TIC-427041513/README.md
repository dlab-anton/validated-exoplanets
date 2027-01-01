# TOI-5814.01: a statistically validated planet, 2.4 Earth radii, 6.2544 days (TIC 427041513)

TOI-5814.01 is a statistically validated planet around TOI-5814 (TIC 427041513), 105 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5814.01 | 6.25439 | 2.44 | 2.3 % | 0.61 % | 0.39 % | validated |

![Folded light and single transits of TOI-5814.01, period 6.25439 days](TOI-5814.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5814.01 was first listed by TESS project on 2022-10-12.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 23 repeating dips of TOI-5814.01 every 6.25439 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.39 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5814.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the star varies, and the depth depends a little on how many pixels are added up.
- TOI-5814.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the star varies.
- TOI-5814.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-5814.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-5814.01, [Burt et al. (2025)](https://zenodo.org/records/15660705): the planet candidate was still uncertain.
- TOI-5814.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TOI-5814.01, [exofinder](https://github.com/colindm/exofinder): the star varies strongly, and a signal at 23 days comes from this.
- TOI-5814.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5814.01: false-positive probability 0.39 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 13.1 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5814_TIC-427041513.json](TOI-5814_TIC-427041513.json).
- Public light-curve file list: [TOI-5814_TIC-427041513_light-curve-files.csv](TOI-5814_TIC-427041513_light-curve-files.csv).
- Folded light and transit tables: [TOI-5814.01_transit_folded_light.csv](TOI-5814.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5814.01_folded-light.csv](TOI-5814.01_folded-light.csv), [TOI-5814.01_transits.csv](TOI-5814.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5814, TIC 427041513, Gaia DR3 and DR4 2054644292068475136, 2MASS J20195358+3300357, WISE J201953.59+330035.6.
- Alternate spellings: TOI5814, TIC-427041513, TIC427041513.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
