# TIC 327937530.91: a statistically validated planet, 3.2 Earth radii, 36.0227 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 327937530.91 is a statistically validated planet around TIC 327937530, 147 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 327937530.91 | 36.02270 | 3.16 | 1.2 % | 0.38 % | 0.19 % | validated |

![Folded light and single transits of TIC 327937530.91, period 36.02270 days](TIC-327937530.91_transit.svg)

## Who found it

- In the lists I searched, TIC 327937530.91 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). DataCite, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TIC 327937530.91 every 36.02270 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.19 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 327937530.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- What I measure for TIC 327937530.91: false-positive probability 0.19 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.4 sigma (`fpp_91.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-327937530.json](TIC-327937530.json).
- Public light-curve file list: [TIC-327937530_light-curve-files.csv](TIC-327937530_light-curve-files.csv).
- Folded light and transit tables: [TIC-327937530.91_transit_folded_light.csv](TIC-327937530.91_transit_folded_light.csv) (the numbers of the picture), [TIC-327937530.91_folded-light.csv](TIC-327937530.91_folded-light.csv), [TIC-327937530.91_transits.csv](TIC-327937530.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 327937530, Gaia DR3 and DR4 4702081477848170496, 2MASS J00092117-7102298, WISE J000921.40-710230.4, APASS 33481158.
- Alternate spellings: TIC-327937530, TIC327937530.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
