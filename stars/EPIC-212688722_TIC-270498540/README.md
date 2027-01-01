# EPIC 212688722.01: a statistically validated planet, 6.5 Earth radii, 5.7356 days (TIC 270498540)

> Updated on 2026-12-31: corrected who listed the signal first.

EPIC 212688722.01 is a statistically validated planet around EPIC 212688722 (TIC 270498540), 2063 parsecs away, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212688722.01 | 5.73557 | 6.51 | 0.27 % | 0.19 % | 0.11 % | validated |

![Folded light and single transits of EPIC 212688722.01, period 5.73557 days](EPIC-212688722.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 212688722.01 was first listed by Dattilo et al. 2019.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public K2 light curves show 23 repeating dips of EPIC 212688722.01 every 5.73557 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.11 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212688722_TIC-270498540.json](EPIC-212688722_TIC-270498540.json).
- Public light-curve file list: [EPIC-212688722_TIC-270498540_light-curve-files.csv](EPIC-212688722_TIC-270498540_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212688722.01_transit_folded_light.csv](EPIC-212688722.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-212688722.01_folded-light.csv](EPIC-212688722.01_folded-light.csv), [EPIC-212688722.01_transits.csv](EPIC-212688722.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 212688722, TIC 270498540, Gaia DR3 and DR4 3618260568194784256, 2MASS J13451047-0832096, WISE J134510.47-083209.6.
- Alternate spellings: EPIC-212688722, EPIC212688722, TIC-270498540, TIC270498540.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
