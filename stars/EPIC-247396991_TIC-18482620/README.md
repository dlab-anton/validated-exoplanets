# EPIC 247396991.01: a statistically validated planet, 2.2 Earth radii, 14.6183 days (TIC 18482620)

EPIC 247396991.01 is a statistically validated planet around EPIC 247396991 (TIC 18482620), 368 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 247396991.01 | 14.61834 | 2.21 | 3.9 % | 1.7 % | 0.83 % | validated |

![Folded light and single transits of EPIC 247396991.01, period 14.61834 days](EPIC-247396991.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 247396991.01 was first listed by Dattilo and co-authors on 2019-03-25.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 4 usable dips for EPIC 247396991.01 (period 14.61834 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.83 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.9 %); Gaia's limits on unseen companions bring it down.
- EPIC 247396991.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Other listings


EPIC 247396991.01 — I found 4 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-247396991_TIC-18482620.json](EPIC-247396991_TIC-18482620.json).
- Public light-curve file list: [EPIC-247396991_TIC-18482620_light-curve-files.csv](EPIC-247396991_TIC-18482620_light-curve-files.csv).
- Folded light and transit tables: [EPIC-247396991.01_transit_folded_light.csv](EPIC-247396991.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-247396991.01_folded-light.csv](EPIC-247396991.01_folded-light.csv), [EPIC-247396991.01_transits.csv](EPIC-247396991.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 247396991, TIC 18482620, Gaia DR3 and DR4 3412684638631962368, 2MASS J04463974+2122187, WISE J044639.76+212218.5.
- Alternate spellings: EPIC-247396991, EPIC247396991, TIC-18482620, TIC18482620.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
