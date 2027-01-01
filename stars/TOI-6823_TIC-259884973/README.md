# TOI-6823.01: a statistically validated planet, 5.5 Earth radii, 2.8411 days (TIC 259884973)

TOI-6823.01 is a statistically validated planet around TOI-6823 (TIC 259884973), 436 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6823.01 | 2.84112 | 5.50 | 3.7 % | 1.7 % | 1 % | validated |

![Folded light and single transits of TOI-6823.01, period 2.84112 days](TOI-6823.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6823.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user feigelson on 2023-03-01.

A search of 43 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 77 repeating dips of TOI-6823.01 every 2.84112 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.7 %); Gaia's limits on unseen companions bring it down.
- TOI-6823.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-6823.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-6823.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6823.01, [A list of Sector 95 on Skydex](https://github.com/WoshuaJolk/skydex/blob/main/findings/code/tic-231696754-eclipsing-companion/vetted_s95.csv): the depth depends on how many pixels are added up.
- What I measure for TOI-6823.01: false-positive probability 1 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 31.5 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6823_TIC-259884973.json](TOI-6823_TIC-259884973.json).
- Public light-curve file list: [TOI-6823_TIC-259884973_light-curve-files.csv](TOI-6823_TIC-259884973_light-curve-files.csv).
- Folded light and transit tables: [TOI-6823.01_transit_folded_light.csv](TOI-6823.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6823.01_folded-light.csv](TOI-6823.01_folded-light.csv), [TOI-6823.01_transits.csv](TOI-6823.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6823, TIC 259884973, Gaia DR3 and DR4 4646659284283692928, 2MASS J02430157-7030509, WISE J024301.52-703051.2.
- Alternate spellings: TOI6823, TIC-259884973, TIC259884973.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
