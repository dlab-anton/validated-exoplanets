# KOI-914.01: a statistically validated planet, 2.5 Earth radii, 3.8867 days (TIC 158834933)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

KOI-914.01 is a statistically validated planet around KOI-914 (KIC 8552201, TIC 158834933), 1131 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-914.01 | 3.88665 | 2.53 | 11 % | 1.3 % | 1.2 % | validated |

![Folded light and single transits of KOI-914.01, period 3.88665 days](KOI-914.01_transit.svg)

## Who found it

- In the lists I searched, KOI-914.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 318 usable dips for KOI-914.01 (period 3.88665 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 30 percent, so KOI-914.01 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (11 % and 8.7 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- KOI-914.01, [The Kepler project's own table](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html): the centre of all light near the star lies off the star.
- KOI-914.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165), [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670): the score for a planet is low or unsure.
- KOI-914.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- What I measure for KOI-914.01: false-positive probability 1.2 percent, nearby false-positive probability 0 percent, on-target probability 0.9998, signal-to-noise 42.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-914_TIC-158834933.json](KOI-914_TIC-158834933.json).
- Public light-curve file list: [KOI-914_TIC-158834933_light-curve-files.csv](KOI-914_TIC-158834933_light-curve-files.csv).
- Folded light and transit tables: [KOI-914.01_transit_folded_light.csv](KOI-914.01_transit_folded_light.csv) (the numbers of the picture), [KOI-914.01_folded-light.csv](KOI-914.01_folded-light.csv), [KOI-914.01_transits.csv](KOI-914.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-914, KIC 8552201, KIC 8552202, TIC 158834933, Gaia DR3 and DR4 2127129355607745664.
- Alternate spellings: KOI914, KIC-8552201, KIC8552201, KIC-8552202, KIC8552202, TIC-158834933.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
