# EPIC 210736056.91: a statistically validated planet, 1.3 Earth radii, 9.9496 days (TIC 113953280)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 210736056.91 is a statistically validated planet around EPIC 210736056 (TIC 113953280), 142 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 210736056.91 | 9.94960 | 1.33 | 6.4 % | 2.1 % | 1.4 % | validated |

![Folded light and single transits of EPIC 210736056.91, period 9.94960 days](EPIC-210736056.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 210736056.91 was first listed by Vidar87 on Zooniverse on 2017-09-13 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=728815); newly validated here.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 6 usable dips 9.9496 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.4 %); Gaia's limits on unseen companions bring it down.
- EPIC 210736056.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-210736056_TIC-113953280.json](EPIC-210736056_TIC-113953280.json).
- Public light-curve file list: [EPIC-210736056_TIC-113953280_light-curve-files.csv](EPIC-210736056_TIC-113953280_light-curve-files.csv).
- Folded light and transit tables: [EPIC-210736056.91_transit_folded_light.csv](EPIC-210736056.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-210736056.91_folded-light.csv](EPIC-210736056.91_folded-light.csv), [EPIC-210736056.91_transits.csv](EPIC-210736056.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 210736056, TIC 113953280, Gaia DR3 and DR4 56950239849717248, 2MASS J03373544+1853472, WISE J033735.46+185346.7.
- Alternate spellings: EPIC-210736056, EPIC210736056, TIC-113953280, TIC113953280.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
