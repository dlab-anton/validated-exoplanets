# TOI-875.01: a statistically validated planet, 2.5 Earth radii, 11.0151 days (TIC 14165625)

TOI-875.01 is a statistically validated planet around TOI-875 (TIC 14165625), 106 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-875.01 | 11.01510 | 2.46 | 1.3 % | 0.31 % | 0.16 % | validated |

![Folded light and single transits of TOI-875.01, period 11.01510 days](TOI-875.01_transit.svg)

## Who found it

- TOI-875.01 was first listed by TESS project on 2019-07-12.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, ESO and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TOI-875.01 every 11.01510 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-875.01, [Giacalone et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021AJ....161...24G): their test puts the false-positive chance at 4 per cent, leaving it unvalidated.
- TOI-875.01, [lost-transits](https://zenodo.org/records/25645510): the transit times are uneven, failing a straight-line test with p-value 0.00018.
- TOI-875.01, [lost-transits](https://zenodo.org/records/25645510): their straight-line timing test fails with a p-value of 0.00018.
- TOI-875.01, [lost-transits](https://zenodo.org/records/25645510): their summary flags uneven transit times and says to review it first.
- TOI-875.01, [Giacalone et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021AJ....161...24G): their test finds a 4 per cent false-positive chance involving nearby stars.
- TOI-875.01, [Cacciapuoti et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022MNRAS.513..102C): in sector 5, changing starlight causes an unusual event.
- What I measure for TOI-875.01: false-positive probability 0.16 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 13.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/b7498a1f40d5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-875_TIC-14165625.json](TOI-875_TIC-14165625.json).
- Public light-curve file list: [TOI-875_TIC-14165625_light-curve-files.csv](TOI-875_TIC-14165625_light-curve-files.csv).
- Folded light and transit tables: [TOI-875.01_folded-light.csv](TOI-875.01_folded-light.csv), [TOI-875.01_transits.csv](TOI-875.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/b7498a1f40d5/src/astronomy/again.py) (`python3 ../../programs/b7498a1f40d5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/b7498a1f40d5/src/astronomy/twice.py --odds .` (or [twice](../../programs/b7498a1f40d5/tools/twice)).
- Star identifiers: TOI-875, TIC 14165625, Gaia DR3 and DR4 4820828591913853696, 2MASS J05120890-3742313, WISE J051208.92-374230.8.
- Alternate spellings: TOI875, TIC-14165625, TIC14165625.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
