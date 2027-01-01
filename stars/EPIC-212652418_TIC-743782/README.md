# EPIC 212652418.01: a statistically validated planet, 2.7 Earth radii, 19.1353 days (TIC 743782)

EPIC 212652418.01 is a statistically validated planet around EPIC 212652418 (TIC 743782), 436 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212652418.01 | 19.13533 | 2.68 | 5.4 % | 2.3 % | 1.3 % | validated |

![Folded light and single transits of EPIC 212652418.01, period 19.13533 days](EPIC-212652418.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 212652418.01 was first listed by Kruse and co-authors on 2019-07-25 (UTC); newly validated here. Also listed by Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 4 usable dips 19.1353 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.4 %); Gaia's limits on unseen companions bring it down.
- EPIC 212652418.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Other listings


EPIC 212652418.01 — I found 2 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212652418_TIC-743782.json](EPIC-212652418_TIC-743782.json).
- Public light-curve file list: [EPIC-212652418_TIC-743782_light-curve-files.csv](EPIC-212652418_TIC-743782_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212652418.01_transit_folded_light.csv](EPIC-212652418.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-212652418.01_folded-light.csv](EPIC-212652418.01_folded-light.csv), [EPIC-212652418.01_transits.csv](EPIC-212652418.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 212652418, TIC 743782, Gaia DR3 and DR4 3618083684261605248, 2MASS J13413348-0923271, WISE J134133.47-092327.0.
- Alternate spellings: EPIC-212652418, EPIC212652418, TIC-743782, TIC743782.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
