# WITHDRAWN: EPIC 211552050.01: validation withdrawn, 1.9 Earth radii, 3.5446 days (TIC 46364379)

> **EPIC 211552050.01 was withdrawn on 2026-12-31.** A more precise search found a second dip outside the transits. Noise alone makes one this strong in only 1 of 392 searches (4897 of 1920000), so the dip is probably real. A planet passes only if noise makes such a dip in at least 1 of 370 searches (0.27 percent, 3 sigma). A real second dip can mean two stars instead of a planet, so I no longer call EPIC 211552050.01 validated. The earlier, coarser search gave 73.5 percent, which passed. I cannot tell whether the star is a pair. The signal stays a candidate. The earlier record stays below and nothing was deleted.

> Updated on 2026-12-31: corrected which telescope recorded the dips.

I have withdrawn the earlier statistical validation for EPIC 211552050 (TIC 46364379), 212 parsecs away, from the Transiting Exoplanet Survey Satellite (TESS) and K2; this page keeps the record.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211552050.01 | 3.54462 | 1.89 | 5.7 % | 2 % | 0.96 % | withdrawn |

![Folded light and single transits of EPIC 211552050.01, period 3.54462 days](EPIC-211552050.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211552050.01 was first listed by Yu et al. 2018.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite and Gemini did not answer on 2026-12-29.

## Why it was previously validated

- K2 recorded 17 usable dips for EPIC 211552050.01 (period 3.54462 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.96 percent. All 24 validation rules passed before withdrawal ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. The earlier validation rested on statistics, not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211552050_TIC-46364379.json](EPIC-211552050_TIC-46364379.json).
- Public light-curve file list: [EPIC-211552050_TIC-46364379_light-curve-files.csv](EPIC-211552050_TIC-46364379_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211552050.01_transit_folded_light.csv](EPIC-211552050.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211552050.01_folded-light.csv](EPIC-211552050.01_folded-light.csv), [EPIC-211552050.01_transits.csv](EPIC-211552050.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211552050, TIC 46364379, Gaia DR3 and DR4 608634665851137408, 2MASS J08533844+1352098, WISE J085338.44+135209.6.
- Alternate spellings: EPIC-211552050, EPIC211552050, TIC-46364379, TIC46364379.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
