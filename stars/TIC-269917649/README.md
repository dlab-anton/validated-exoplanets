# TIC 269917649.91: a statistically validated planet, 2.7 Earth radii, 10.5049 days

TIC 269917649.91 is a statistically validated planet around TIC 269917649, 261 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 269917649.91 | 10.50486 | 2.66 | 1.3 % | 0.5 % | 0.27 % | validated |

![Folded light and single transits of TIC 269917649.91, period 10.50486 days](TIC-269917649.91_transit.svg)

## Who found it

- TIC 269917649.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 14 repeating dips of TIC 269917649.91 every 10.50486 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.27 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 269917649.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 269917649.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- What I measure for TIC 269917649.91: false-positive probability 0.27 percent, nearby false-positive probability 1.9e-05 percent, on-target probability 0.9996, signal-to-noise 9.5 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/cdd655b225ab/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-269917649.json](TIC-269917649.json).
- Public light-curve file list: [TIC-269917649_light-curve-files.csv](TIC-269917649_light-curve-files.csv).
- Folded light and transit tables: [TIC-269917649.91_folded-light.csv](TIC-269917649.91_folded-light.csv), [TIC-269917649.91_transits.csv](TIC-269917649.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/cdd655b225ab/src/astronomy/again.py) (`python3 ../../programs/cdd655b225ab/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/cdd655b225ab/src/astronomy/twice.py --odds .` (or [twice](../../programs/cdd655b225ab/tools/twice)).
- Star identifiers: TIC 269917649, Gaia DR3 and DR4 5188215769383311104, 2MASS J10085383-8900066, WISE J100854.22-890006.6, TYC 9519-00403-1.
- Alternate spellings: TIC-269917649, TIC269917649.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
