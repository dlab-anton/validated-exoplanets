# EPIC 211365543.01: a statistically validated planet, 1.7 Earth radii, 5.2657 days (TIC 366528275)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

EPIC 211365543.01 is a statistically validated planet around EPIC 211365543 (TIC 366528275), 501 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211365543.01 | 5.26568 | 1.65 | 1.4 % | 0.64 % | 0.39 % | validated |

![Folded light and single transits of EPIC 211365543.01, period 5.26568 days](EPIC-211365543.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211365543.01 was first listed by Pope et al. 2016.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 18 usable dips for EPIC 211365543.01 (period 5.26568 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.39 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 211365543.01, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): odd and even transits seemed unequally deep, and the light goes up and down like a wave.
- What I measure for EPIC 211365543.01: false-positive probability 0.39 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.2 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211365543_TIC-366528275.json](EPIC-211365543_TIC-366528275.json).
- Public light-curve file list: [EPIC-211365543_TIC-366528275_light-curve-files.csv](EPIC-211365543_TIC-366528275_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211365543.01_transit_folded_light.csv](EPIC-211365543.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211365543.01_folded-light.csv](EPIC-211365543.01_folded-light.csv), [EPIC-211365543.01_transits.csv](EPIC-211365543.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211365543, TIC 366528275, Gaia DR3 and DR4 600924787238826368, 2MASS J08294882+1105083, WISE J082948.81+110508.2.
- Alternate spellings: EPIC-211365543, EPIC211365543, TIC-366528275, TIC366528275.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
