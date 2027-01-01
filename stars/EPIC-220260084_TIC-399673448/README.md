# EPIC 220260084.01: a statistically validated planet, 2.4 Earth radii, 16.9639 days (TIC 399673448)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

EPIC 220260084.01 is a statistically validated planet around EPIC 220260084 (TIC 399673448), 589 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 220260084.01 | 16.96392 | 2.41 | 1 % | 0.46 % | 0.38 % | validated |

![Folded light and single transits of EPIC 220260084.01, period 16.96392 days](EPIC-220260084.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 220260084.01 was first listed by Dattilo et al. 2019.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded two usable dips 16.9639 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.38 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 220260084.01, [Planodia transit search](https://zenodo.org/records/23680650): their search picked up the same 8.5-day pattern on nearby stars.
- What I measure for EPIC 220260084.01: false-positive probability 0.38 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.1 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-220260084_TIC-399673448.json](EPIC-220260084_TIC-399673448.json).
- Public light-curve file list: [EPIC-220260084_TIC-399673448_light-curve-files.csv](EPIC-220260084_TIC-399673448_light-curve-files.csv).
- Folded light and transit tables: [EPIC-220260084.01_transit_folded_light.csv](EPIC-220260084.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-220260084.01_folded-light.csv](EPIC-220260084.01_folded-light.csv), [EPIC-220260084.01_transits.csv](EPIC-220260084.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 220260084, TIC 399673448, Gaia DR3 and DR4 2535434750924586240, 2MASS J01203195+0146450, WISE J012031.97+014644.7.
- Alternate spellings: EPIC-220260084, EPIC220260084, TIC-399673448, TIC399673448.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
