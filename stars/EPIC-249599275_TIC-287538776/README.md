# EPIC 249599275.01: a statistically validated planet, 2.3 Earth radii, 11.2926 days (TIC 287538776)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 249599275.01 is a statistically validated planet around EPIC 249599275 (TIC 287538776), 411 parsecs away, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 249599275.01 | 11.29261 | 2.29 | 2.7 % | 1.2 % | 0.76 % | validated |

![Folded light and single transits of EPIC 249599275.01, period 11.29261 days](EPIC-249599275.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 249599275.01 was first listed by ProtoJeb21 on Zooniverse on 2018-05-22 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/534098?comment=1061999); newly validated here. Also listed by Dattilo et al. 2019, 2019-03-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public K2 light curves show 7 repeating dips of EPIC 249599275.01 every 11.29261 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.76 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 249599275.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives a false-positive chance of 36.5 per cent.
- EPIC 249599275.01, [MobinX/nasa-tabnet-exoplanet](https://github.com/MobinX/nasa-tabnet-exoplanet): their classifier gives a false-positive chance of 22.8 per cent.
- What I measure for EPIC 249599275.01: false-positive probability 0.76 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 19.3 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-249599275_TIC-287538776.json](EPIC-249599275_TIC-287538776.json).
- Public light-curve file list: [EPIC-249599275_TIC-287538776_light-curve-files.csv](EPIC-249599275_TIC-287538776_light-curve-files.csv).
- Folded light and transit tables: [EPIC-249599275.01_transit_folded_light.csv](EPIC-249599275.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-249599275.01_folded-light.csv](EPIC-249599275.01_folded-light.csv), [EPIC-249599275.01_transits.csv](EPIC-249599275.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 249599275, TIC 287538776, Gaia DR3 and DR4 6241855772049650944, 2MASS J15450592-2030466, WISE J154505.92-203046.6.
- Alternate spellings: EPIC-249599275, EPIC249599275, TIC-287538776, TIC287538776.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
