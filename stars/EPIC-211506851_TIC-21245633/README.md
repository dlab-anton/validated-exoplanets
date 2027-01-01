# EPIC 211506851.01: a statistically validated planet, 2.9 Earth radii, 10.5437 days (TIC 21245633)

EPIC 211506851.01 is a statistically validated planet around EPIC 211506851 (TIC 21245633), 387 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211506851.01 | 10.54368 | 2.92 | 1.3 % | 0.58 % | 0.43 % | validated |

![Folded light and single transits of EPIC 211506851.01, period 10.54368 days](EPIC-211506851.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211506851.01 was first listed by Zink and co-authors on 2021-09-06 (UTC); newly validated here. Also listed by Berger et al. 2026.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 4 usable dips 10.5437 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.43 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found


EPIC 211506851.01 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 0.4253%, below my limit of 1.5%. 8 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211506851_TIC-21245633.json](EPIC-211506851_TIC-21245633.json).
- Public light-curve file list: [EPIC-211506851_TIC-21245633_light-curve-files.csv](EPIC-211506851_TIC-21245633_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211506851.01_transit_folded_light.csv](EPIC-211506851.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211506851.01_folded-light.csv](EPIC-211506851.01_folded-light.csv), [EPIC-211506851.01_transits.csv](EPIC-211506851.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211506851, TIC 21245633, Gaia DR3 and DR4 603248192747218560, 2MASS J08370138+1314097, WISE J083701.38+131409.4.
- Alternate spellings: EPIC-211506851, EPIC211506851, TIC-21245633, TIC21245633.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
