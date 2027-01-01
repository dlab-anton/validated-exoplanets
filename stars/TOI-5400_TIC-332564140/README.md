# TOI-5400.01: a statistically validated planet, 4.3 Earth radii, 19.8067 days (TIC 332564140)

TOI-5400.01 is a statistically validated planet around TOI-5400 (TIC 332564140), 204 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5400.01 | 19.80674 | 4.34 | 2.3 % | 0.8 % | 0.38 % | validated |

![Folded light and single transits of TOI-5400.01, period 19.80674 days](TOI-5400.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5400.01 was first listed by TESS project on 2022-03-24.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TOI-5400.01 every 19.80674 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.38 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5400.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): their score leaves a chance for two stars that eclipse each other.
- TOI-5400.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-5400.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- What I measure for TOI-5400.01: false-positive probability 0.38 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 23.8 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5400_TIC-332564140.json](TOI-5400_TIC-332564140.json).
- Public light-curve file list: [TOI-5400_TIC-332564140_light-curve-files.csv](TOI-5400_TIC-332564140_light-curve-files.csv).
- Folded light and transit tables: [TOI-5400.01_transit_folded_light.csv](TOI-5400.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5400.01_folded-light.csv](TOI-5400.01_folded-light.csv), [TOI-5400.01_transits.csv](TOI-5400.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5400, TIC 332564140, Gaia DR3 and DR4 5732196703386223616, 2MASS J09073437-1420233, WISE J090734.32-142023.5.
- Alternate spellings: TOI5400, TIC-332564140, TIC332564140.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
