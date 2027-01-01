# EPIC 206414361.01: a statistically validated planet, 1.4 Earth radii, 3.4768 days (TIC 38154097)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 206414361.01 is a statistically validated planet around EPIC 206414361 (TIC 38154097), 151 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 206414361.01 | 3.47677 | 1.37 | 3.9 % | 1.47 % | 0.98 % | validated |

![Folded light and single transits of EPIC 206414361.01, period 3.47677 days](EPIC-206414361.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 206414361.01 was first listed by Vidar87 on Zooniverse on 2017-10-09 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=753577); newly validated here. Also listed by Kruse et al. 2019, 2019-07-25 (UTC).

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 15 usable dips for EPIC 206414361.01 (period 3.47677 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.98 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 206414361.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their first classifier gives a false-positive chance of 22.2 per cent.
- What I measure for EPIC 206414361.01: false-positive probability 0.98 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.5 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-206414361_TIC-38154097.json](EPIC-206414361_TIC-38154097.json).
- Public light-curve file list: [EPIC-206414361_TIC-38154097_light-curve-files.csv](EPIC-206414361_TIC-38154097_light-curve-files.csv).
- Folded light and transit tables: [EPIC-206414361.01_transit_folded_light.csv](EPIC-206414361.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-206414361.01_folded-light.csv](EPIC-206414361.01_folded-light.csv), [EPIC-206414361.01_transits.csv](EPIC-206414361.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 206414361, TIC 38154097, Gaia DR3 and DR4 2620681777211394688, 2MASS J22110375-0623417, WISE J221103.79-062342.6.
- Alternate spellings: EPIC-206414361, EPIC206414361, TIC-38154097, TIC38154097.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
