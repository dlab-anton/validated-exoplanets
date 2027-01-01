# EPIC 211679060.01: a statistically validated planet, 2.7 Earth radii, 12.5996 days (TIC 437043882)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

EPIC 211679060.01 is a statistically validated planet around EPIC 211679060 (TIC 437043882), 630 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211679060.01 | 12.59957 | 2.70 | 3 % | 1.46 % | 0.99 % | validated |

![Folded light and single transits of EPIC 211679060.01, period 12.59957 days](EPIC-211679060.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211679060.01 was first listed by Zink et al. 2021.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 4 usable dips 12.5996 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.99 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 211679060.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives a false-positive chance of 40 per cent.
- EPIC 211679060.01, [ogienet/marion-survey](https://github.com/ogienet/marion-survey): their table pairs two dips 25.2 days apart, twice the candidate period.
- What I measure for EPIC 211679060.01: false-positive probability 0.99 percent, nearby false-positive probability 0 percent, on-target probability 0.9981, signal-to-noise 10.8 sigma (`fpp_01.json`). All rules hold, also those for the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211679060_TIC-437043882.json](EPIC-211679060_TIC-437043882.json).
- Public light-curve file list: [EPIC-211679060_TIC-437043882_light-curve-files.csv](EPIC-211679060_TIC-437043882_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211679060.01_transit_folded_light.csv](EPIC-211679060.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211679060.01_folded-light.csv](EPIC-211679060.01_folded-light.csv), [EPIC-211679060.01_transits.csv](EPIC-211679060.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211679060, TIC 437043882, Gaia DR3 and DR4 610553622879604352, 2MASS J08565974+1537599, WISE J085659.73+153759.8.
- Alternate spellings: EPIC-211679060, EPIC211679060, TIC-437043882, TIC437043882.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
