# TOI-7060.01: a statistically validated planet, 2.7 Earth radii, 5.8498 days (TIC 469810663)

TOI-7060.01 is a statistically validated planet around TOI-7060 (TIC 469810663), 191 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7060.01 | 5.84976 | 2.74 | 1.4 % | 0.46 % | 0.23 % | validated |

![Folded light and single transits of TOI-7060.01, period 5.84976 days](TOI-7060.01_transit.svg)

## Who found it

- TOI-7060.01 was first listed by TESS project on 2024-10-03.

A search of 41 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 23 repeating dips of TOI-7060.01 every 5.84976 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-7060.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7060.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7060.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): depth varies with pixels added up, and the centre of light may shift north.
- TOI-7060.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- What I measure for TOI-7060.01: false-positive probability 0.23 percent, nearby false-positive probability 6.5e-06 percent, on-target probability 0.9999, signal-to-noise 12.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/b7498a1f40d5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7060_TIC-469810663.json](TOI-7060_TIC-469810663.json).
- Public light-curve file list: [TOI-7060_TIC-469810663_light-curve-files.csv](TOI-7060_TIC-469810663_light-curve-files.csv).
- Folded light and transit tables: [TOI-7060.01_folded-light.csv](TOI-7060.01_folded-light.csv), [TOI-7060.01_transits.csv](TOI-7060.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/b7498a1f40d5/src/astronomy/again.py) (`python3 ../../programs/b7498a1f40d5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/b7498a1f40d5/src/astronomy/twice.py --odds .` (or [twice](../../programs/b7498a1f40d5/tools/twice)).
- Star identifiers: TOI-7060, TIC 469810663, Gaia DR3 and DR4 6422154857002439168, 2MASS J20001141-7158007, WISE J200011.34-715800.7.
- Alternate spellings: TOI7060, TIC-469810663, TIC469810663.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
