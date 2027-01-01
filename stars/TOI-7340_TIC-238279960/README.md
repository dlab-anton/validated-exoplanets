# TOI-7340.02: a statistically validated planet, 2.8 Earth radii, 3.4441 days (TIC 238279960)

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-7340.02 is a statistically validated planet around TOI-7340 (TIC 238279960), 130 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7340.02 | 3.44413 | 2.81 | 1.2 % | 0.33 % | 0.18 % | validated |

![Folded light and single transits of TOI-7340.02, period 3.44413 days](TOI-7340.02_transit.svg)

## Who found it

- In the lists I searched, TOI-7340.02 was first listed by TESS project on 2025-04-10.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TOI-7340.02 every 3.44413 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images rule out 4 of 5 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.18 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-7340.02, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7340.02, [Collier and Derfer (2026)](https://auto-fpp.com/): their automated fit of the dip did not settle.
- What I measure for TOI-7340.02: false-positive probability 0.18 percent, nearby false-positive probability 8.8e-05 percent, on-target probability 0.3047, signal-to-noise 13.1 sigma (`fpp_02.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7340_TIC-238279960.json](TOI-7340_TIC-238279960.json).
- Public light-curve file list: [TOI-7340_TIC-238279960_light-curve-files.csv](TOI-7340_TIC-238279960_light-curve-files.csv).
- Folded light and transit tables: [TOI-7340.02_transit_folded_light.csv](TOI-7340.02_transit_folded_light.csv) (the numbers of the picture), [TOI-7340.02_folded-light.csv](TOI-7340.02_folded-light.csv), [TOI-7340.02_transits.csv](TOI-7340.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7340, TIC 238279960, Gaia DR3 2773733967596184192, Gaia DR3 and DR4 2773733967597220608, 2MASS J23591192+1728527.
- Alternate spellings: TOI7340, TIC-238279960, TIC238279960.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
