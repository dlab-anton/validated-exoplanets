# EPIC 248740571.01: a statistically validated planet, 2.3 Earth radii, 9.0323 days (TIC 392848730)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 248740571.01 is a statistically validated planet around EPIC 248740571 (TIC 392848730), 453 parsecs away, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 248740571.01 | 9.03226 | 2.31 | 2.2 % | 0.98 % | 0.66 % | validated |

![Folded light and single transits of EPIC 248740571.01, period 9.03226 days](EPIC-248740571.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 248740571.01 was first listed by ProtoJeb21 on Zooniverse on 2018-01-14 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/487915?comment=866361); newly validated here. Also listed by zoo3hans on Zooniverse, 2018-05-13 (UTC), https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/537078?comment=1049103; Dattilo et al. 2019, 2019-03-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); 1 more in the star's record.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public K2 light curves show 5 repeating dips of EPIC 248740571.01 every 9.03226 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.66 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 248740571.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives a false-positive chance of 37 per cent.
- EPIC 248740571.01, [Dattilo et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..169D): lists a candidate, but an undefined 0.46 value could mean a low planet score.
- What I measure for EPIC 248740571.01: false-positive probability 0.66 percent, nearby false-positive probability 0 percent, on-target probability 0.9980, signal-to-noise 18.0 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-248740571_TIC-392848730.json](EPIC-248740571_TIC-392848730.json).
- Public light-curve file list: [EPIC-248740571_TIC-392848730_light-curve-files.csv](EPIC-248740571_TIC-392848730_light-curve-files.csv).
- Folded light and transit tables: [EPIC-248740571.01_transit_folded_light.csv](EPIC-248740571.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-248740571.01_folded-light.csv](EPIC-248740571.01_folded-light.csv), [EPIC-248740571.01_transits.csv](EPIC-248740571.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 248740571, TIC 392848730, Gaia DR3 and DR4 3869843500237682688, 2MASS J10352669+0915133, WISE J103526.67+091513.7.
- Alternate spellings: EPIC-248740571, EPIC248740571, TIC-392848730, TIC392848730.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
