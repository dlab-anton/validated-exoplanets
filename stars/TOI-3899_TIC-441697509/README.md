# TOI-3899.01: a statistically validated planet, 2.7 Earth radii, 5.2072 days (TIC 441697509)

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-3899.01 is a statistically validated planet around TOI-3899 (TIC 441697509), 193 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-3899.01 | 5.20717 | 2.66 | 4.8 % | 1.7 % | 1 % | validated |

![Folded light and single transits of TOI-3899.01, period 5.20717 days](TOI-3899.01_transit.svg)

## Who found it

- In the lists I searched, TOI-3899.01 was first listed by TESS project on 2021-06-23.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TOI-3899.01 every 5.20717 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.8 % and 1.4 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-3899.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-3899.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-3899.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their search found the signal again at only 3.6 times the noise, below their limit of 7.
- What I measure for TOI-3899.01: false-positive probability 1 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 12.9 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-3899_TIC-441697509.json](TOI-3899_TIC-441697509.json).
- Public light-curve file list: [TOI-3899_TIC-441697509_light-curve-files.csv](TOI-3899_TIC-441697509_light-curve-files.csv).
- Folded light and transit tables: [TOI-3899.01_transit_folded_light.csv](TOI-3899.01_transit_folded_light.csv) (the numbers of the picture), [TOI-3899.01_folded-light.csv](TOI-3899.01_folded-light.csv), [TOI-3899.01_transits.csv](TOI-3899.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-3899, TIC 441697509, Gaia DR3 and DR4 1611565329682814720, 2MASS J14153666+5749178, WISE J141536.54+574917.5.
- Alternate spellings: TOI3899, TIC-441697509, TIC441697509.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
