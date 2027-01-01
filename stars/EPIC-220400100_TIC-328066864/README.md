# EPIC 220400100.01: a statistically validated planet, 2.4 Earth radii, 10.7945 days (TIC 328066864)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

EPIC 220400100.01 is a statistically validated planet around EPIC 220400100 (TIC 328066864), 248 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 220400100.01 | 10.79446 | 2.38 | 2.2 % | 0.73 % | 0.51 % | validated |

![Folded light and single transits of EPIC 220400100.01, period 10.79446 days](EPIC-220400100.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 220400100.01 was first listed by Dattilo et al. 2019.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 6 usable dips for EPIC 220400100.01 (period 10.79446 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.51 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 220400100.01, [Christiansen et al. (2022)](https://doi.org/10.3847/1538-3881/ac5c4c): their estimated chance of a false alarm exceeded the 1 per cent limit.
- EPIC 220400100.01, [Scaling K2. V. Statistical Validation of 60 (2022)](https://doi.org/10.3847/1538-3881/ac5c4c): they put the chance of a false alarm at 3.6 per cent.
- What I measure for EPIC 220400100.01: false-positive probability 0.51 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 24.6 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-220400100_TIC-328066864.json](EPIC-220400100_TIC-328066864.json).
- Public light-curve file list: [EPIC-220400100_TIC-328066864_light-curve-files.csv](EPIC-220400100_TIC-328066864_light-curve-files.csv).
- Folded light and transit tables: [EPIC-220400100.01_transit_folded_light.csv](EPIC-220400100.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-220400100.01_folded-light.csv](EPIC-220400100.01_folded-light.csv), [EPIC-220400100.01_transits.csv](EPIC-220400100.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 220400100, TIC 328066864, Gaia DR3 and DR4 2554244130700741504, 2MASS J00392335+0443037, WISE J003923.38+044303.9.
- Alternate spellings: EPIC-220400100, EPIC220400100, TIC-328066864, TIC328066864.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
