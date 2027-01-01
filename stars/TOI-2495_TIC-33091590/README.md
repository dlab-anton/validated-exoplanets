# TOI-2495.01: a statistically validated planet, 1.6 Earth radii, 7.7811 days (TIC 33091590)

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-2495.01 is a statistically validated planet around TOI-2495 (TIC 33091590), 43 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2495.01 | 7.78111 | 1.58 | 3.7 % | 0.5 % | 0.46 % | validated |

![Folded light and single transits of TOI-2495.01, period 7.78111 days](TOI-2495.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2495.01 was first listed by TESS project on 2021-02-19.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-2495.01 every 7.78111 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.46 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.7 % and 0.19 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2495.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-2495.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-2495.01, [Hunt v2](https://zenodo.org/records/24571362): a neighbouring star is close enough to be the source of the dip.
- TOI-2495.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-2495.01, [lost-transits](https://zenodo.org/records/25645510): an automated search did not find the signal again.
- TOI-2495.01, [lost-transits](https://zenodo.org/records/25645510): another period fits the dips almost as well.
- TOI-2495.01, [Gillis et al. (2026)](https://arxiv.org/abs/2602.23364): their search did not find the signal, which is weak.
- TOI-2495.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their search found the signal again at only 6.0 times the noise, below their limit of 7.
- What I measure for TOI-2495.01: false-positive probability 0.46 percent, nearby false-positive probability 0 percent, on-target probability 0.9995, signal-to-noise 7.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2495_TIC-33091590.json](TOI-2495_TIC-33091590.json).
- Public light-curve file list: [TOI-2495_TIC-33091590_light-curve-files.csv](TOI-2495_TIC-33091590_light-curve-files.csv).
- Folded light and transit tables: [TOI-2495.01_transit_folded_light.csv](TOI-2495.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2495.01_folded-light.csv](TOI-2495.01_folded-light.csv), [TOI-2495.01_transits.csv](TOI-2495.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2495, TIC 33091590, Gaia DR3 and DR4 3101630222157629056, 2MASS J06591847-0449416, WISE J065918.47-044941.7.
- Alternate spellings: TOI2495, TIC-33091590, TIC33091590.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
