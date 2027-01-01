# TOI-6992.01: a statistically validated planet, 2.5 Earth radii, 15.1390 days (TIC 259330386)

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-6992.01 is a statistically validated planet around TOI-6992 (TIC 259330386), 83 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6992.01 | 15.13903 | 2.54 | 4.7 % | 0.83 % | 0.49 % | validated |

![Folded light and single transits of TOI-6992.01, period 15.13903 days](TOI-6992.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6992.01 was first listed by TESS project on 2024-05-30.

A search of 47 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TOI-6992.01 every 15.13903 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.49 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.7 % and 1.3 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6992.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-6992.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-6992.01, [Semedo (2026)](https://zenodo.org/records/25430916): Gaia shows a faint hint of an orbit of 14 days around the star.
- TOI-6992.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-6992.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their search found the signal again at only 4.2 times the noise, below their limit of 7.
- What I measure for TOI-6992.01: false-positive probability 0.49 percent, nearby false-positive probability 0 percent, on-target probability 0.9996, signal-to-noise 13.4 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6992_TIC-259330386.json](TOI-6992_TIC-259330386.json).
- Public light-curve file list: [TOI-6992_TIC-259330386_light-curve-files.csv](TOI-6992_TIC-259330386_light-curve-files.csv).
- Folded light and transit tables: [TOI-6992.01_transit_folded_light.csv](TOI-6992.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6992.01_folded-light.csv](TOI-6992.01_folded-light.csv), [TOI-6992.01_transits.csv](TOI-6992.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6992, TIC 259330386, Gaia DR3 and DR4 260432974154018304, 2MASS J04425160+5131389, WISE J044251.64+513138.1.
- Alternate spellings: TOI6992, TIC-259330386, TIC259330386.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
