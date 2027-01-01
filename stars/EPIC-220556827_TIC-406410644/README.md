# EPIC 220556827.01: a statistically validated planet, 2.7 Earth radii, 6.5308 days (TIC 406410644)

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 220556827.01 is a statistically validated planet around EPIC 220556827 (TIC 406410644), 251 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 220556827.01 | 6.53075 | 2.74 | 3.5 % | 1.1 % | 0.57 % | validated |

![Folded light and single transits of EPIC 220556827.01, period 6.53075 days](EPIC-220556827.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 220556827.01 was first listed by ProtoJeb21 on Zooniverse on 2017-05-29 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=583053); newly validated here. Also listed by Dattilo et al. 2019, 2019-03-25 (UTC); Kruse et al. 2019, 2019-07-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); 1 more in the star's record.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 7 usable dips for EPIC 220556827.01 (period 6.53075 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.57 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found


EPIC 220556827.01 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 0.5667%, below my limit of 1.5%. 8 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-220556827_TIC-406410644.json](EPIC-220556827_TIC-406410644.json).
- Public light-curve file list: [EPIC-220556827_TIC-406410644_light-curve-files.csv](EPIC-220556827_TIC-406410644_light-curve-files.csv).
- Folded light and transit tables: [EPIC-220556827.01_transit_folded_light.csv](EPIC-220556827.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-220556827.01_folded-light.csv](EPIC-220556827.01_folded-light.csv), [EPIC-220556827.01_transits.csv](EPIC-220556827.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 220556827, TIC 406410644, Gaia DR3 and DR4 2580690752603003136, 2MASS J00551936+0803255, WISE J005519.33+080325.0.
- Alternate spellings: EPIC-220556827, EPIC220556827, TIC-406410644, TIC406410644.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
