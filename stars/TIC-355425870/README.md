# TIC 355425870.01: a statistically validated planet, 3.9 Earth radii, 6.0071 days

> Updated on 2027-01-01: explained the difference from published odds.

TIC 355425870.01 is a statistically validated planet around TIC 355425870, 150 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 355425870.01 | 6.00706 | 3.93 | 0.63 % | 0.18 % | 0.12 % | validated |

![Folded light and single transits of TIC 355425870.01, period 6.00706 days](TIC-355425870.01_transit.svg)

## Who found it

- In the lists I searched, TIC 355425870.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user kunimoto on 2025-10-01.

A search of 44 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 34 repeating dips of TIC 355425870.01 every 6.00706 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.12 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 355425870.01, [macrogrants/skydex](https://github.com/macrogrants/skydex): their automated check flags an off-target signal, a closer neighbour, uneven halves, and aperture issues.
- What I measure for TIC 355425870.01: false-positive probability 0.12 percent, nearby false-positive probability 0 percent, on-target probability 0.9985, signal-to-noise 23.2 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Later comparison with published odds

- Kunimoto et al. (2025, TESS) gave TIC 355425870.01 a false-positive probability of 0.0199 (limit 0.015) and a nearby one of 0.0084 (limit 0.001).

Nearby stars make up 0.84 percent in it, and without them 1.16 percent is left. My pixel test rules out all 6 catalogued neighbours within 65 arcseconds. With their own pixel test the same table gives a reliability of 98.8 percent.


## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-355425870.json](TIC-355425870.json).
- Public light-curve file list: [TIC-355425870_light-curve-files.csv](TIC-355425870_light-curve-files.csv).
- Folded light and transit tables: [TIC-355425870.01_transit_folded_light.csv](TIC-355425870.01_transit_folded_light.csv) (the numbers of the picture), [TIC-355425870.01_folded-light.csv](TIC-355425870.01_folded-light.csv), [TIC-355425870.01_transits.csv](TIC-355425870.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 355425870, Gaia DR3 and DR4 4972012407101428096, 2MASS J00052202-5344419, WISE J000521.87-534443.4, APASS 26102624.
- Alternate spellings: TIC-355425870, TIC355425870.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
