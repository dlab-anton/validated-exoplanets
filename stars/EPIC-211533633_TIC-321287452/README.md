# EPIC 211533633.01: a statistically validated planet, 1.6 Earth radii, 2.1268 days (TIC 321287452)

EPIC 211533633.01 is a statistically validated planet around EPIC 211533633 (TIC 321287452), 108 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211533633.01 | 2.12678 | 1.64 | 4 % | 0.45 % | 0.51 % | validated |

![Folded light and single transits of EPIC 211533633.01, period 2.12678 days](EPIC-211533633.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211533633.01 was first listed by Yu et al. 2018.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS and K2 light curves show 27 repeating dips of EPIC 211533633.01 every 2.12678 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.51 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, EPIC 211533633.01 still has a false-positive probability of 0.52 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211533633_TIC-321287452.json](EPIC-211533633_TIC-321287452.json).
- Public light-curve file list: [EPIC-211533633_TIC-321287452_light-curve-files.csv](EPIC-211533633_TIC-321287452_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211533633.01_transit_folded_light.csv](EPIC-211533633.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211533633.01_folded-light.csv](EPIC-211533633.01_folded-light.csv), [EPIC-211533633.01_transits.csv](EPIC-211533633.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211533633, TIC 321287452, Gaia DR3 and DR4 606227182062699008, 2MASS J09095323+1336465, WISE J090953.20+133646.4.
- Alternate spellings: EPIC-211533633, EPIC211533633, TIC-321287452, TIC321287452.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
