# TOI-1655.01: a statistically validated planet, 3.6 Earth radii, 3.2787 days (TIC 266500992)

TOI-1655.01 is a statistically validated planet around TOI-1655 (TIC 266500992), 163 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1655.01 | 3.27867 | 3.63 | 2.1 % | 0.66 % | 0.4 % | validated |

![Folded light and single transits of TOI-1655.01, period 3.27867 days](TOI-1655.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1655.01 was first listed by TESS project on 2020-01-29.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 17 repeating dips of TOI-1655.01 every 3.27867 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 47 of 48 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.1 % and 0.34 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-1655.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-1655.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-1655.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-1655.01, [TESS candidates with Gaia binary orbits](https://zenodo.org/records/24857121): an eclipsing pair of stars stands 116 arcseconds away.
- What I measure for TOI-1655.01: false-positive probability 0.4 percent, nearby false-positive probability 0 percent, on-target probability 0.9490, signal-to-noise 24.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1655_TIC-266500992.json](TOI-1655_TIC-266500992.json).
- Public light-curve file list: [TOI-1655_TIC-266500992_light-curve-files.csv](TOI-1655_TIC-266500992_light-curve-files.csv).
- Folded light and transit tables: [TOI-1655.01_transit_folded_light.csv](TOI-1655.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1655.01_folded-light.csv](TOI-1655.01_folded-light.csv), [TOI-1655.01_transits.csv](TOI-1655.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1655, TIC 266500992, Gaia DR3 and DR4 251049570120983808, 2MASS J04044131+5215254, WISE J040441.32+521525.2.
- Alternate spellings: TOI1655, TIC-266500992, TIC266500992.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
