# TOI-5582.01: a statistically validated planet, 5.2 Earth radii, 4.5113 days (TIC 392064198)

> Updated on 2026-12-30: says that one test, which is shown and does not decide, is not met.

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-5582.01 is a statistically validated planet around TOI-5582 (TIC 392064198), 528 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5582.01 | 4.51130 | 5.17 | 16 % | 0.26 % | 0.13 % | validated |

![Folded light and single transits of TOI-5582.01, period 4.51130 days](TOI-5582.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5582.01 was first listed by TESS project on 2022-05-17.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 37 repeating dips of TOI-5582.01 every 4.51130 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.13 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (16 % and 16 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-5582.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-5582.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their table flags that the light also varies outside the dips.
- What I measure for TOI-5582.01: false-positive probability 0.13 percent, nearby false-positive probability 0.00032 percent, on-target probability 0.9974, signal-to-noise 13.5 sigma (`fpp_01.json`). All rules that decide hold, also those for the source of the light. One more test is shown and does not decide: one part of the light shows no clear dip where dips should be; the numbers are in `RULES.md`.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5582_TIC-392064198.json](TOI-5582_TIC-392064198.json).
- Public light-curve file list: [TOI-5582_TIC-392064198_light-curve-files.csv](TOI-5582_TIC-392064198_light-curve-files.csv).
- Folded light and transit tables: [TOI-5582.01_transit_folded_light.csv](TOI-5582.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5582.01_folded-light.csv](TOI-5582.01_folded-light.csv), [TOI-5582.01_transits.csv](TOI-5582.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5582, TIC 392064198, Gaia DR3 and DR4 885923389478367872, 2MASS J07223351+3025058, WISE J072233.51+302506.0.
- Alternate spellings: TOI5582, TIC-392064198, TIC392064198.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
