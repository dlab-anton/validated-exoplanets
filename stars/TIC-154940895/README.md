# TIC 154940895.91: a statistically validated planet, 1.2 Earth radii, 4.8992 days

TIC 154940895.91 is a statistically validated planet around TIC 154940895, 61 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 154940895.91 | 4.89920 | 1.19 | 6.6 % | 1.1 % | 0.85 % | validated |

![Folded light and single transits of TIC 154940895.91, period 4.89920 days](TIC-154940895.91_transit.svg)

## Who found it

- TIC 154940895.91 was first listed by Tschudi in arXiv:2607.23781, as a planet candidate named TOI-4572.03 on 2026-07-26.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 53 repeating dips of TIC 154940895.91 every 4.89920 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.85 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 154940895.91, [Brown (2026)](https://zenodo.org/records/23297362): the signal stays below the limit of their search, and some dips fall where the telescope was disturbed.
- TIC 154940895.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 154940895.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the colours of the star hint at a second star.
- TIC 154940895.91, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TIC 154940895.91, [Tschudi (2026)](https://arxiv.org/abs/2607.23781): the odds of a false alarm lie above the limit, and a test for instrument noise stays open.
- TIC 154940895.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a weak second dip half an orbit later.
- What I measure for TIC 154940895.91: false-positive probability 0.85 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.8 sigma (`fpp_91.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/cdd655b225ab/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-154940895.json](TIC-154940895.json).
- Public light-curve file list: [TIC-154940895_light-curve-files.csv](TIC-154940895_light-curve-files.csv).
- Folded light and transit tables: [TIC-154940895.91_folded-light.csv](TIC-154940895.91_folded-light.csv), [TIC-154940895.91_transits.csv](TIC-154940895.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/cdd655b225ab/src/astronomy/again.py) (`python3 ../../programs/cdd655b225ab/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/cdd655b225ab/src/astronomy/twice.py --odds .` (or [twice](../../programs/cdd655b225ab/tools/twice)).
- Star identifiers: TIC 154940895, TOI-4572, Gaia DR3 and DR4 1729157887819347968, 2MASS J14000698+8836420, WISE J140010.21+883643.1.
- Alternate spellings: TIC-154940895, TIC154940895, TOI4572.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
