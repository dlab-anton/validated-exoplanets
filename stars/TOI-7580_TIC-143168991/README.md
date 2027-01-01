# TOI-7580: 2 statistically validated planets, .02 (5.9285 days), .03 (12.2972 days) (TIC 143168991)

TOI-7580 (TIC 143168991), 109 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7580.02 | 5.92853 | 2.24 | 3.4 % | 0.72 % | 0.48 % | validated |
| TOI-7580.03 | 12.29716 | 3.01 | 1.8 % | 0.53 % | 0.098 % | validated |

![Folded light and single transits of TOI-7580.02, period 5.92853 days](TOI-7580.02_transit.svg)

![Folded light and single transits of TOI-7580.03, period 12.29716 days](TOI-7580.03_transit.svg)

## Who found it

- In the lists I searched, TOI-7580.02 was first listed by TESS project on 2025-11-20.
- In the lists I searched, TOI-7580.03 was first listed by TESS project on 2025-11-20.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28.

## Why these pass as planets

- Public TESS light curves show 15 dips of TOI-7580.02 (5.92853 days) and 5 dips of TOI-7580.03 (12.29716 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out most nearby stars as the source of the dips: 14 of 15 for .02. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.48 percent and 0.098 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (3.4 % and 0.7 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .03: with public TRICERATOPS alone it would not pass (1.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7580.03, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- What I measure for TOI-7580.03: false-positive probability 0.098 percent, nearby false-positive probability 0 percent, on-target probability 0.9998, signal-to-noise 16.7 sigma (`fpp_03.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7580_TIC-143168991.json](TOI-7580_TIC-143168991.json).
- Public light-curve file list: [TOI-7580_TIC-143168991_light-curve-files.csv](TOI-7580_TIC-143168991_light-curve-files.csv).
- Folded light and transit tables: [TOI-7580.02_transit_folded_light.csv](TOI-7580.02_transit_folded_light.csv) (the numbers of the picture), [TOI-7580.02_folded-light.csv](TOI-7580.02_folded-light.csv), [TOI-7580.02_transits.csv](TOI-7580.02_transits.csv), [TOI-7580.03_transit_folded_light.csv](TOI-7580.03_transit_folded_light.csv) (the numbers of the picture), [TOI-7580.03_folded-light.csv](TOI-7580.03_folded-light.csv), [TOI-7580.03_transits.csv](TOI-7580.03_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7580, TIC 143168991, Gaia DR3 and DR4 2891308525527988736, 2MASS J05593604-3007582, WISE J055936.03-300758.7.
- Alternate spellings: TOI7580, TIC-143168991, TIC143168991.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
