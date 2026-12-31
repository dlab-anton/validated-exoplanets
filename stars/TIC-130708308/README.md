# TIC 130708308.92: a statistically validated planet, 2.9 Earth radii, 18.8517 days

TIC 130708308.92 is a statistically validated planet around TIC 130708308, 198 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 130708308.92 | 18.85175 | 2.88 | 1 % | 1 % | 0.88 % | validated |

![Folded light and single transits of TIC 130708308.92, period 18.85175 days](TIC-130708308.92_transit.svg)

## Who found it

- TIC 130708308.92 was not in any public candidate list I searched.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 4 repeating dips of TIC 130708308.92 every 18.85175 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.88 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 130708308.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their single-star motion error is high at 1.657, hinting at an unseen companion.
- What I measure for TIC 130708308.92: false-positive probability 0.88 percent, nearby false-positive probability 3.2e-05 percent, on-target probability 0.9980, signal-to-noise 8.9 sigma (`fpp_92.json`). All rules hold, also those for the source of the light. The third data release of Gaia gave a motion error of 1.66; the longer data of the fourth give 1.01, as for a single star.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4aa1e73853d4/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-130708308.json](TIC-130708308.json).
- Public light-curve file list: [TIC-130708308_light-curve-files.csv](TIC-130708308_light-curve-files.csv).
- Folded light and transit tables: [TIC-130708308.92_folded-light.csv](TIC-130708308.92_folded-light.csv), [TIC-130708308.92_transits.csv](TIC-130708308.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4aa1e73853d4/src/astronomy/again.py) (`python3 ../../programs/4aa1e73853d4/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4aa1e73853d4/src/astronomy/twice.py --odds .` (or [twice](../../programs/4aa1e73853d4/tools/twice)).
- Star identifiers: TIC 130708308, Gaia DR3 and DR4 3469741389374283136, 2MASS J12251119-3045212, WISE J122511.16-304521.5, TYC 7233-00337-1.
- Alternate spellings: TIC-130708308, TIC130708308.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-31: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
