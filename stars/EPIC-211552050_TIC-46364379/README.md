# EPIC 211552050.01: a statistically validated planet, 1.9 Earth radii, 3.5446 days (TIC 46364379)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

EPIC 211552050.01 is a statistically validated planet around EPIC 211552050 (TIC 46364379), 212 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211552050.01 | 3.54462 | 1.89 | 5.7 % | 2 % | 0.96 % | validated |

![Folded light and single transits of EPIC 211552050.01, period 3.54462 days](EPIC-211552050.01_transit.svg)

## Who found it

- EPIC 211552050.01 was first listed by Yu et al. 2018.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 17 usable dips for EPIC 211552050.01 (period 3.54462 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.96 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.7 %); Gaia's limits on unseen companions bring it down.
- EPIC 211552050.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/9e1af00c678a/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211552050_TIC-46364379.json](EPIC-211552050_TIC-46364379.json).
- Public light-curve file list: [EPIC-211552050_TIC-46364379_light-curve-files.csv](EPIC-211552050_TIC-46364379_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211552050.01_folded-light.csv](EPIC-211552050.01_folded-light.csv), [EPIC-211552050.01_transits.csv](EPIC-211552050.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/9e1af00c678a/src/astronomy/again.py) (`python3 ../../programs/9e1af00c678a/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/9e1af00c678a/src/astronomy/twice.py --odds .` (or [twice](../../programs/9e1af00c678a/tools/twice)).
- Star identifiers: EPIC 211552050, TIC 46364379, Gaia DR3 and DR4 608634665851137408, 2MASS J08533844+1352098, WISE J085338.44+135209.6.
- Alternate spellings: EPIC-211552050, EPIC211552050, TIC-46364379, TIC46364379.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2026-12-31: corrected which telescope recorded the dips. Earlier versions remain in the repository log.
